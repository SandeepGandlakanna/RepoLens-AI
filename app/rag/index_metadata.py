import json
from pathlib import Path
from datetime import datetime, timezone
from threading import RLock
import os
import tempfile


METADATA_FILE = Path("data/index_metadata.json")

metadata_lock = RLock()


def load_metadata():

    with metadata_lock:

        if not METADATA_FILE.exists():
            return {}

        with METADATA_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)


def save_metadata(metadata):

    with metadata_lock:

        METADATA_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_path = None

        try:

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=METADATA_FILE.parent,
                delete=False
            ) as file:

                temp_path = file.name

                json.dump(
                    metadata,
                    file,
                    indent=4
                )

            os.replace(
                temp_path,
                METADATA_FILE
            )

        finally:

            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)


def get_repository_metadata(repo_name):

    metadata = load_metadata()

    return metadata.get(repo_name.lower())


def update_repository_metadata(
    repo_name,
    branch,
    commit_sha,
    indexed_files,
    indexed_chunks,
    chunk_ids,
    config
):

    with metadata_lock:

        metadata = load_metadata()

        metadata[repo_name.lower()] = {
            "branch": branch,
            "commit_sha": commit_sha,
            "indexed_files": indexed_files,
            "indexed_chunks": indexed_chunks,
            "chunk_ids": sorted(chunk_ids),
            "config": config,
            "status": "completed",
            "last_indexed_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        save_metadata(metadata)