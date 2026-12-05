from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="GitHub Repository Analysis Agent",
    description="AI-powered repository analysis using MCP and RAG",
    version="1.0.0"
)

app.include_router(router)

@app.get("/")
def home():
    return {
        "message": "GitHub Repository Analysis Agent"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}