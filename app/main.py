import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl, Field

from app.ingestion.github_client import GitHubClient
from app.rag.rag_chain import ask_repository_question
from app.services.ingestion_service import index_repository

load_dotenv()



@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.github_client = GitHubClient()

    yield

    await app.state.github_client.close()


app = FastAPI(
    title="CodeMind AI",
    description="AI-powered GitHub Codebase Assistant",
    version="1.0.0",
    lifespan=lifespan
)

# CORS: JSON POST from the Vercel frontend is a non-simple request.
# allow_credentials=True cannot be combined with "*"; the UI does not send cookies.
FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000,https://codemind-ai-umber.vercel.app",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS or ["*"],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RepositoryRequest(BaseModel):
    github_url: HttpUrl


class ChatRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000
    )


@app.get("/")
def home():
    return {
        "message": "Welcome to CodeMind AI",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/api/v1/repositories/preview")
async def preview_repository(request: RepositoryRequest):

    github_client = app.state.github_client

    try:
        result = await github_client.fetch_repository_files(
            str(request.github_url)
        )

        return {
            "repository": result["repository"],
            "total_files_found": result["total_files_found"],
            "files_selected": result["files_selected"],
            "files_downloaded": result["files_downloaded"],
            "sample_files": [
                file["path"] for file in result["files"][:15]
            ]
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=502, detail=str(error))

@app.post("/api/v1/repositories/index")
async def index_github_repository(request: RepositoryRequest):

    github_client = app.state.github_client

    try:
        result = await index_repository(
            github_client=github_client,
            github_url=str(request.github_url)
        )

        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except RuntimeError as error:
        raise HTTPException(status_code=502, detail=str(error))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Repository indexing failed: {str(error)}"
        )

@app.post("/api/v1/repositories/{repository_id:path}/chat")
def chat_with_repository(
    repository_id: str,
    request: ChatRequest
):
    try:
        result = ask_repository_question(
            question=request.question,
            repository_id=repository_id,
            k=5
        )

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate answer: {str(error)}"
        )
