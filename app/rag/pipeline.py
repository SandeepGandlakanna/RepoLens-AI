from app.github.client import GitHubClient

from app.rag.index_metadata import (
    get_repository_metadata,
    update_repository_metadata
)

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv
from threading import RLock

import hashlib
import json
import time

load_dotenv()


# ---------------- CONFIGURATION ----------------

MAX_FILES = 10
MAX_CHUNKS = 100
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
BATCH_SIZE = 20
BATCH_INTERVAL = 15

EMBEDDING_MODEL = "models/gemini-embedding-001"

index_lock = RLock()


# ---------------- REPOSITORY INFORMATION ----------------

def get_repository_version(repo_url):

    github = GitHubClient()

    try:

        owner, repo = github.parse_repo_url(repo_url)

        details = github.get_repo_details(owner, repo)

        branch = details["default_branch"]

        commit_sha = github.get_latest_commit_sha(
            owner,
            repo,
            branch
        )

        return {
            "owner": owner,
            "repo": repo,
            "repo_name": f"{owner}/{repo}".lower(),
            "branch": branch,
            "commit_sha": commit_sha
        }

    finally:
        github.close()


# ---------------- REPOSITORY INGESTION ----------------

def ingest_repository(
    repo_url,
    max_files=MAX_FILES,
    version=None
):

    if version is None:
        version = get_repository_version(repo_url)

    github = GitHubClient()

    try:

        files = github.get_multiple_files(
            version["owner"],
            version["repo"],
            version["commit_sha"],
            max_files=max_files
        )

        documents = []

        for file in files:

            documents.append({
                "content": file["content"],
                "metadata": {
                    "repository": version["repo_name"],
                    "file_path": file["file_path"],
                    "branch": version["branch"]
                }
            })

        return documents

    finally:
        github.close()


# ---------------- DOCUMENT CHUNKING ----------------

def chunk_documents(documents):

    langchain_docs = []

    for doc in documents:

        langchain_docs.append(
            Document(
                page_content=doc["content"],
                metadata=doc["metadata"]
            )
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        add_start_index=True
    )

    return splitter.split_documents(langchain_docs)


# ---------------- EMBEDDING MODEL ----------------

def get_embeddings():

    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL
    )


# ---------------- REPOSITORY NAME ----------------

def get_repository_name(repo_url):

    github = GitHubClient()

    try:

        owner, repo = github.parse_repo_url(repo_url)

        return f"{owner}/{repo}".lower()

    finally:
        github.close()


# ---------------- COLLECTION NAME ----------------

def get_collection_name(repo_url):

    repo_name = get_repository_name(repo_url)

    return "repo_" + hashlib.sha256(
        repo_name.encode()
    ).hexdigest()[:32]


# ---------------- UNIQUE CHUNK ID ----------------

def generate_chunk_id(chunk, repo_name):

    content_hash = hashlib.sha256(
        chunk.page_content.encode("utf-8")
    ).hexdigest()

    unique_key = json.dumps([
        repo_name,
        chunk.metadata["branch"],
        chunk.metadata["file_path"],
        chunk.metadata["start_index"],
        content_hash
    ])

    return hashlib.sha256(
        unique_key.encode("utf-8")
    ).hexdigest()


# ---------------- LOAD VECTOR STORE ----------------

def load_vectorstore(repo_url):

    return Chroma(
        collection_name=get_collection_name(repo_url),
        embedding_function=get_embeddings(),
        persist_directory="data/chroma_db"
    )


# ---------------- RETRY MECHANISM ----------------

def add_documents_with_retry(
    vectorstore,
    documents,
    ids,
    max_retries=3
):

    delay = 15

    for attempt in range(max_retries + 1):

        try:

            vectorstore.add_documents(
                documents=documents,
                ids=ids
            )

            return

        except Exception as error:

            error_message = str(error).lower()

            is_rate_limit = (
                "429" in error_message
                or "resource_exhausted" in error_message
            )

            if not is_rate_limit:
                raise

            if attempt == max_retries:
                raise

            print(
                f"[RAG] Rate limit reached. "
                f"Retrying in {delay} seconds..."
            )

            time.sleep(delay)

            delay *= 2


# ---------------- INCREMENTAL INDEXING ----------------

def create_vectorstore(
    chunks,
    repo_url,
    batch_size=BATCH_SIZE
):

    if not chunks:
        raise ValueError("No chunks available for indexing.")

    if batch_size <= 0:
        raise ValueError("Batch size must be positive.")

    vectorstore = load_vectorstore(repo_url)

    repo_name = get_repository_name(repo_url)

    existing_ids = set(
        vectorstore.get(include=[])["ids"]
    )

    expected_ids = set()

    new_chunks = []
    new_ids = []

    for chunk in chunks:

        chunk_id = generate_chunk_id(
            chunk,
            repo_name
        )

        if chunk_id in expected_ids:
            continue

        expected_ids.add(chunk_id)

        if chunk_id not in existing_ids:

            new_chunks.append(chunk)
            new_ids.append(chunk_id)

    unchanged_chunks = len(
        expected_ids & existing_ids
    )

    print("[RAG] Total chunks:", len(expected_ids))
    print("[RAG] Unchanged chunks:", unchanged_chunks)
    print("[RAG] New or changed chunks:", len(new_chunks))

    total_chunks = len(new_chunks)

    for start in range(0, total_chunks, batch_size):

        batch = new_chunks[start:start + batch_size]

        batch_ids = new_ids[start:start + batch_size]

        add_documents_with_retry(
            vectorstore=vectorstore,
            documents=batch,
            ids=batch_ids
        )

        processed = min(
            start + batch_size,
            total_chunks
        )

        print(
            f"[RAG] Indexed "
            f"{processed}/{total_chunks} new chunks"
        )

        if processed < total_chunks:

            print("[RAG] Batch interval...")

            time.sleep(BATCH_INTERVAL)

    stored_ids = set(
        vectorstore.get(include=[])["ids"]
    )

    missing_ids = expected_ids - stored_ids

    if missing_ids:

        raise RuntimeError(
            f"Index incomplete: "
            f"{len(missing_ids)} chunks missing."
        )

    outdated_ids = stored_ids - expected_ids

    if outdated_ids:

        print(
            "[RAG] Removing outdated chunks:",
            len(outdated_ids)
        )

        outdated_ids = list(outdated_ids)

        for start in range(
            0, len(outdated_ids), batch_size
        ):

            vectorstore.delete(
                ids=outdated_ids[start:start + batch_size]
            )

    final_ids = set(
        vectorstore.get(include=[])["ids"]
    )

    if final_ids != expected_ids:
        raise RuntimeError("Final index verification failed.")

    print("[RAG] Index verification successful")

    return vectorstore


# ---------------- INDEX CONFIGURATION ----------------

def get_index_config(max_files):

    return {
        "max_files": max_files,
        "max_chunks": MAX_CHUNKS,
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "embedding_model": EMBEDDING_MODEL,
        "index_version": 1
    }


# ---------------- VERSION-AWARE INDEXING ----------------

def ensure_repository_indexed(
    repo_url,
    max_files=MAX_FILES
):

    with index_lock:

        print("[RAG] Checking repository version...")

        version = get_repository_version(repo_url)

        repo_name = version["repo_name"]

        branch = version["branch"]

        commit_sha = version["commit_sha"]

        config = get_index_config(max_files)

        metadata = get_repository_metadata(repo_name)

        vectorstore = load_vectorstore(repo_url)

        print("[RAG] Branch:", branch)
        print("[RAG] Latest commit:", commit_sha[:12])

        # Check whether existing index can be reused

        if metadata:

            same_version = (
                metadata.get("commit_sha") == commit_sha
                and metadata.get("branch") == branch
                and metadata.get("config") == config
                and metadata.get("status") == "completed"
            )

            if same_version:

                expected_ids = set(
                    metadata.get("chunk_ids", [])
                )

                existing_ids = set(
                    vectorstore.get(include=[])["ids"]
                )

                if expected_ids and expected_ids == existing_ids:

                    print("[RAG] Repository unchanged")
                    print("[RAG] Existing index reused")

                    return vectorstore

                print("[RAG] Index incomplete. Repairing...")

            else:

                print(
                    "[RAG] Repository version or "
                    "configuration changed"
                )

        else:

            print("[RAG] No previous metadata found")

        # Fetch repository files at the selected commit

        documents = ingest_repository(
            repo_url,
            max_files=max_files,
            version=version
        )

        if not documents:

            raise ValueError(
                "No supported repository files found."
            )

        chunks = chunk_documents(documents)

        chunks = chunks[:MAX_CHUNKS]

        if not chunks:
            raise ValueError("No chunks generated.")

        print("[RAG] Documents:", len(documents))
        print("[RAG] Chunks:", len(chunks))

        vectorstore = create_vectorstore(
            chunks,
            repo_url
        )

        chunk_ids = {
            generate_chunk_id(chunk, repo_name)
            for chunk in chunks
        }

        indexed_files = {
            chunk.metadata["file_path"]
            for chunk in chunks
        }

        # Save metadata only after successful indexing

        update_repository_metadata(
            repo_name=repo_name,
            branch=branch,
            commit_sha=commit_sha,
            indexed_files=len(indexed_files),
            indexed_chunks=len(chunk_ids),
            chunk_ids=chunk_ids,
            config=config
        )

        print("[RAG] Repository metadata saved")
        print("[RAG] Repository index ready")

        return vectorstore


# ---------------- DOCUMENT RETRIEVAL ----------------

def retrieve_documents(
    repo_url,
    question,
    k=3
):

    with index_lock:

        vectorstore = ensure_repository_indexed(
            repo_url
        )

        retriever = vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": k}
        )

        documents = retriever.invoke(question)

        return documents


# ---------------- TESTING ----------------

if __name__ == "__main__":

    repo_url = "https://github.com/fastapi/fastapi"

    question = input("Enter your question: ")

    documents = retrieve_documents(
        repo_url,
        question,
        k=3
    )

    print("\nRetrieved chunks:", len(documents))

    for i, doc in enumerate(documents, start=1):

        print(f"\n--- Chunk {i} ---")

        print("Source:", doc.metadata["file_path"])

        print("Content:")
        print(doc.page_content)