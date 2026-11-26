
import asyncio

from app.ingestion.github_client import GitHubClient
from app.services.ingestion_service import index_repository


async def main():

    github_client = GitHubClient()

    try:
        result = await index_repository(
            github_client,
            "https://github.com/octocat/Hello-World"
        )

        print("\nINDEXING RESULT")
        print("-" * 40)

        for key, value in result.items():
            print(f"{key}: {value}")

    finally:
        await github_client.close()


if __name__ == "__main__":
    asyncio.run(main())
