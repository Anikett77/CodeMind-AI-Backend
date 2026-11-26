
import os
import base64
from urllib.parse import urlparse, quote

import httpx


GITHUB_API = "https://api.github.com"

# File extensions that are useful for codebase analysis
ALLOWED_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx",
    ".mjs", ".cjs", ".java", ".cpp", ".c",
    ".h", ".hpp", ".go", ".rs", ".rb",
    ".php", ".cs", ".swift", ".kt",
    ".md", ".json", ".yaml", ".yml",
    ".toml", ".html", ".css", ".scss",
    ".sql", ".sh"
}

SPECIAL_FILES = {
    "dockerfile",
    "makefile",
    "requirements.txt",
    "readme",
    "license",
    "contributing",
    "changelog",
    ".gitignore"
}

EXCLUDED_DIRS = {
    "node_modules", ".git", ".next",
    "dist", "build", "__pycache__",
    ".venv", "venv", "coverage",
    "vendor", "target"
}

MAX_FILE_SIZE = 1_000_000  # 1 MB
MAX_FILES = 300


class GitHubClient:

    def __init__(self):
        self.token = os.getenv("GITHUB_TOKEN")

        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }

        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        self.client = httpx.AsyncClient(
            headers=headers,
            timeout=30.0
        )

    async def close(self):
        await self.client.aclose()

    @staticmethod
    def parse_github_url(url: str):
        """Extract owner and repository name from a GitHub URL."""

        parsed = urlparse(url.strip())

        if parsed.scheme not in ("https", "http"):
            raise ValueError("Only HTTP or HTTPS GitHub URLs are supported.")

        if parsed.hostname != "github.com":
            raise ValueError("Please provide a valid github.com URL.")

        parts = parsed.path.strip("/").split("/")

        if len(parts) != 2 or not all(parts):
            raise ValueError(
                "Invalid URL. Expected: https://github.com/owner/repository"
            )

        owner = parts[0]
        repo = parts[1]

        if repo.endswith(".git"):
            repo = repo[:-4]

        return owner, repo

    async def _get(self, endpoint: str, params=None):
        """Make a GitHub API request."""

        response = await self.client.get(
            f"{GITHUB_API}{endpoint}",
            params=params
        )

        if response.status_code >= 400:
            try:
                message = response.json().get("message", "Unknown error")
            except ValueError:
                message = "GitHub API request failed"

            raise RuntimeError(
                f"GitHub API error ({response.status_code}): {message}"
            )

        return response.json()

    async def get_repository(self, owner: str, repo: str):
        """Fetch repository information."""

        return await self._get(
            f"/repos/{quote(owner, safe='')}/{quote(repo, safe='')}"
        )

    async def get_file_tree(
        self,
        owner: str,
        repo: str,
        branch: str
    ):
        """Fetch repository files recursively."""

        encoded_branch = quote(branch, safe="/")

        data = await self._get(
            f"/repos/{quote(owner, safe='')}/{quote(repo, safe='')}"
            f"/git/trees/{encoded_branch}",
            params={"recursive": "1"}
        )

        if data.get("truncated"):
            raise RuntimeError(
                "GitHub truncated this repository's file tree. "
                "A paginated or subtree-based indexing strategy is needed."
            )

        return data.get("tree", [])

    @staticmethod
    def is_allowed_file(path: str, size: int):
        """Check whether a file should be indexed."""

        if size > MAX_FILE_SIZE:
            return False

        parts = path.lower().split("/")

        if any(part in EXCLUDED_DIRS for part in parts):
            return False

        filename = parts[-1]

        # Never index environment files or common secret files
        if (
            filename.startswith(".env")
            or filename in {
                "id_rsa",
                "id_ed25519",
                "credentials.json",
                "secrets.json"
            }
        ):
            return False

        extension = os.path.splitext(filename)[1]

        return (
            extension in ALLOWED_EXTENSIONS
            or filename in SPECIAL_FILES
        )

    async def get_file_content(
        self,
        owner: str,
        repo: str,
        path: str,
        branch: str
    ):
        """Download and decode an individual repository file."""

        endpoint = (
            f"/repos/{quote(owner, safe='')}/"
            f"{quote(repo, safe='')}/contents/{quote(path, safe='/')}"
        )

        data = await self._get(
            endpoint,
            params={"ref": branch}
        )

        if data.get("type") != "file":
            return None

        if data.get("encoding") != "base64":
            return None

        try:
            content = base64.b64decode(
                data["content"],
                validate=False
            ).decode("utf-8")

            return content

        except (ValueError, UnicodeDecodeError, KeyError):
            return None

    async def fetch_repository_files(self, github_url: str):
        """Fetch repository metadata, tree and source code."""

        owner, repo = self.parse_github_url(github_url)

        # 1. Get repository information
        repository = await self.get_repository(owner, repo)

        branch = repository["default_branch"]

        # 2. Get complete file tree
        tree = await self.get_file_tree(
            owner,
            repo,
            branch
        )

        # 3. Filter files
        selected_files = [
            item for item in tree
            if item.get("type") == "blob"
            and self.is_allowed_file(
                item["path"],
                item.get("size", 0)
            )
        ]

        if len(selected_files) > MAX_FILES:
            selected_files = selected_files[:MAX_FILES]

        # 4. Download file contents
        files = []

        for item in selected_files:
            try:
                content = await self.get_file_content(
                    owner,
                    repo,
                    item["path"],
                    branch
                )

                if content is not None:
                    files.append({
                        "path": item["path"],
                        "content": content,
                        "size": item.get("size", 0)
                    })

            except (RuntimeError, httpx.HTTPError) as error:
                print(f"Skipping {item['path']}: {error}")

        # 5. Return everything
        return {
            "repository": {
                "owner": owner,
                "name": repo,
                "full_name": repository["full_name"],
                "description": repository.get("description"),
                "default_branch": branch,
                "html_url": repository["html_url"],
                "stars": repository["stargazers_count"]
            },
            "total_files_found": len(tree),
            "files_selected": len(selected_files),
            "files_downloaded": len(files),
            "files": files
        }
