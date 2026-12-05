from fastapi import APIRouter, HTTPException

from app.schemas.repository import (
    RepositoryRequest,
    RepositoryResponse
)

from app.agents.workflow import analyze_repository

router = APIRouter()


@router.post("/ask", response_model=RepositoryResponse)
async def ask_repository(request: RepositoryRequest):

    if request.repo_url.host != "github.com":
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid GitHub repository URL."
        )

    try:
        answer = await analyze_repository(
            repo_url=str(request.repo_url),
            question=request.question
        )

        return RepositoryResponse(
            repository=str(request.repo_url),
            answer=answer
        )

    except Exception as error:

        print("[API Error]", error)

        raise HTTPException(
            status_code=500,
            detail="Repository analysis failed."
        )