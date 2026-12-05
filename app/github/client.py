import httpx
from urllib.parse import urlparse
from pathlib import PurePosixPath
import base64
import os
from dotenv import load_dotenv

load_dotenv()


class GitHubClient:

    BASE_URL = "https://api.github.com"

    def __init__(self):

        headers = {
            "Accept": "application/vnd.github+json"
        }

        token = os.getenv("GITHUB_TOKEN")

        if token:
            headers["Authorization"] = f"Bearer {token}"

        self.client = httpx.Client(
            timeout=20.0,
            follow_redirects=True,
            headers=headers
        )

    def parse_repo_url(self, repo_url: str):
        """Extract owner and repository name."""

        parsed_url = urlparse(repo_url)

        if parsed_url.netloc.lower() != "github.com":
            raise ValueError(
                "Please provide a valid GitHub repository URL."
            )

        parts = parsed_url.path.strip("/").split("/")

        if len(parts) < 2 or not parts[0] or not parts[1]:
            raise ValueError("Invalid GitHub repository URL.")

        owner = parts[0]
        repo = parts[1].removesuffix(".git")

        return owner, repo

    def get_repo_details(self, owner: str, repo: str):
        """Fetch repository information."""

        url = f"{self.BASE_URL}/repos/{owner}/{repo}"

        response = self.client.get(url)
        response.raise_for_status()

        return response.json()
    def get_latest_commit_sha( self, owner: str, repo: str, branch: str ):
        """Fetch the latest commit SHA of a branch."""

        url = (
            f"{self.BASE_URL}/repos/{owner}/{repo}"
            f"/commits/{branch}"
        )

        response = self.client.get(url)
        response.raise_for_status()

        data = response.json()

        return data["sha"]
    
    def get_repo_files(
        self,
        owner: str,
        repo: str,
        branch: str
    ):
        """Fetch repository file paths."""

        url = (
            f"{self.BASE_URL}/repos/{owner}/{repo}"
            f"/git/trees/{branch}"
        )

        response = self.client.get(
            url,
            params={"recursive": "1"}
        )

        response.raise_for_status()

        data = response.json()

        files = [
            item["path"]
            for item in data.get("tree", [])
            if item["type"] == "blob"
        ]

        return files

    def get_file_content(
        self,
        owner: str,
        repo: str,
        file_path: str,
        branch: str | None = None
    ):
        """Fetch and decode file content."""

        url = (
            f"{self.BASE_URL}/repos/{owner}/{repo}"
            f"/contents/{file_path}"
        )

        params = {"ref": branch} if branch else {}

        response = self.client.get(
            url,
            params=params
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Expected a file, not a directory.")

        if data.get("encoding") != "base64":
            raise ValueError("Unsupported file encoding.")

        content = base64.b64decode(
            data["content"]
        ).decode("utf-8")

        return content

    def get_multiple_files(
        self,
        owner: str,
        repo: str,
        branch: str,
        max_files: int = 30
    ):
        """Fetch important files from any supported repository."""

        all_files = self.get_repo_files(
            owner,
            repo,
            branch
        )

        ignored_folders = {
            ".github",
            ".git",
            "node_modules",
            "venv",
            ".venv",
            "__pycache__",
            "dist",
            "build",
            "tests",
            "test",
            "coverage",
            "vendor",
            "site-packages"
        }

        ignored_files = {
            "package-lock.json",
            "yarn.lock",
            "pnpm-lock.yaml",
            "poetry.lock",
            "uv.lock"
        }

        source_extensions = {
            ".py",
            ".js",
            ".jsx",
            ".ts",
            ".tsx",
            ".java",
            ".go",
            ".rs",
            ".c",
            ".cpp",
            ".h",
            ".hpp",
            ".cs",
            ".html",
            ".css",
            ".sql",
            ".rb",
            ".php"
        }

        supported_extensions = source_extensions | {
            ".md",
            ".txt",
            ".rst",
            ".json",
            ".yaml",
            ".yml",
            ".toml",
            ".cfg"
        }

        entry_points = {
            "main.py",
            "app.py",
            "server.py",
            "main.go",
            "main.rs",
            "main.java",
            "index.js",
            "index.ts",
            "app.js",
            "app.ts",
            "server.js"
        }

        config_files = {
            "pyproject.toml",
            "requirements.txt",
            "setup.py",
            "setup.cfg",
            "package.json",
            "go.mod",
            "cargo.toml",
            "pom.xml",
            "dockerfile"
        }

        selected_files = []

        # Filter repository files
        for file_path in all_files:

            path = PurePosixPath(file_path)

            filename = path.name.lower()
            extension = path.suffix.lower()

            folders = {
                part.lower()
                for part in path.parts[:-1]
            }

            # Skip unnecessary directories
            if folders & ignored_folders:
                continue

            # Skip lock files
            if filename in ignored_files:
                continue

            # Skip unsupported files
            if (
                extension not in supported_extensions
                and filename not in config_files
            ):
                continue

            selected_files.append(file_path)

        # Normalize repository name
        repo_package = repo.lower().replace("-", "_")

        # Calculate file priority
        def file_priority(file_path):

            path = PurePosixPath(file_path)

            filename = path.name.lower()
            extension = path.suffix.lower()

            folders = {
                part.lower()
                for part in path.parts[:-1]
            }

            # Priority 0: Root README
            if file_path.lower() in {
                "readme.md",
                "readme.rst",
                "readme.txt"
            }:
                return 0

            # Priority 1: Application entry points
            if filename in entry_points:
                return 1

            # Priority 2: Core source files
            if (
                extension in source_extensions
                and filename not in config_files
            ):

                if folders & {
                    "src",
                    "app",
                    "lib",
                    "core",
                    repo_package,
                    repo.lower()
                }:
                    return 2

            # Priority 3: Configuration files
            if filename in config_files:
                return 3

            # Priority 4: Other source files
            if extension in source_extensions:
                return 4

            # Priority 5: Documentation
            if extension in {".md", ".rst", ".txt"}:
                return 5

            # Priority 6: Other supported files
            return 6

        # Sort files according to priority
        selected_files.sort(
            key=lambda file_path: (
                file_priority(file_path),
                len(PurePosixPath(file_path).parts),
                file_path.lower()
            )
        )

        results = []

        # Fetch selected file contents
        for file_path in selected_files:

            if len(results) >= max_files:
                break

            try:

                content = self.get_file_content(
                    owner,
                    repo,
                    file_path,
                    branch=branch
                )

                if not content.strip():
                    continue

                results.append({
                    "file_path": file_path,
                    "content": content
                })

                print(f"[GitHub] Selected: {file_path}")

            except Exception as error:

                print(
                    f"[GitHub] Skipping {file_path}: {error}"
                )

        return results

    def close(self):
        """Close the HTTP client."""

        self.client.close()