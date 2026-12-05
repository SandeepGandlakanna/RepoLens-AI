from langchain_core.tools import tool
from app.rag.pipeline import retrieve_documents


@tool
def search_repository_code(
    repo_url: str,
    question: str
) -> str:
    """Search indexed repository code and documentation
    to answer questions about implementation,
    functionality, and architecture."""

    try:
        documents = retrieve_documents(
            repo_url,
            question,
            k=2
        )

        results = []

        for doc in documents:

            results.append(
                f"Source: {doc.metadata['file_path']}\n"
                f"Content:\n{doc.page_content}"
            )

        return "\n\n".join(results)

    except ValueError as error:
        return str(error)
    except Exception as error:

        if "429" in str(error) or "RESOURCE_EXHAUSTED" in str(error):

            return (
                "Repository indexing failed because the Google "
                "Embeddings API rate limit was exceeded. "
                "Please retry after the quota resets."
            )

        raise