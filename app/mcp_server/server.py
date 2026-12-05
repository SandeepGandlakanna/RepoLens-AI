from mcp.server.fastmcp import FastMCP
from app.github.client import GitHubClient

mcp = FastMCP("GitHub Repository Analysis")


@mcp.tool()
def get_repository_info(repo_url: str) -> dict:
    """Get basic information about a GitHub repository."""

    github = GitHubClient()

    try:
        owner, repo = github.parse_repo_url(repo_url)
        data = github.get_repo_details(owner, repo)

        return {
            "name": data["name"],
            "description": data.get("description"),
            "language": data.get("language"),
            "stars": data["stargazers_count"],
            "forks": data["forks_count"],
            "default_branch": data["default_branch"]
        }

    finally:
        github.close()


@mcp.tool()
def list_repository_files(
    repo_url: str,
    extension: str = "",
    limit: int = 20
) -> list[str]:
    """List repository files with an optional file extension
    filter and a maximum number of results."""

    github = GitHubClient()

    try:
        owner, repo = github.parse_repo_url(repo_url)

        data = github.get_repo_details(owner, repo)

        branch = data["default_branch"]

        files = github.get_repo_files(owner, repo, branch)

        # Filter files by extension
        if extension:
            files = [
                file for file in files
                if file.endswith(extension)
            ]

        # Restrict maximum results
        limit = max(1, min(limit, 100))

        return files[:limit]

    finally:
        github.close()


@mcp.tool()
def read_repository_file(
    repo_url: str,
    file_path: str,
    start_index: int = 0
) -> str:
    """Read a portion of a repository file.
    Returns up to 3000 characters from start_index."""

    github = GitHubClient()

    try:
        owner, repo = github.parse_repo_url(repo_url)

        content = github.get_file_content(
            owner, repo, file_path
        )

        start_index = max(0, start_index)
        end_index = start_index + 3000

        return (
            f"Source: {file_path}\n"
            f"Total characters: {len(content)}\n"
            f"Content:\n{content[start_index:end_index]}"
        )

    finally:
        github.close()

if __name__ == "__main__":
    mcp.run(transport="stdio")