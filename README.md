
# RepoLens AI

### Intelligent GitHub Repository Analysis Agent

RepoLens AI is an Agentic AI application that helps developers
understand GitHub repositories through natural language questions.

It combines the Model Context Protocol (MCP), Retrieval-Augmented
Generation (RAG), and LangGraph to retrieve repository information,
analyze source code, and generate context-aware answers.

## Features

- Natural language GitHub repository analysis.
- Intelligent tool selection using LangGraph.
- Custom MCP server for GitHub operations.
- Semantic source code search using RAG.
- Automatic repository ingestion and indexing.
- Multi-language source code support.
- Intelligent file prioritization.
- Persistent vector storage using ChromaDB.
- Batch embedding processing.
- Incremental indexing using content-based chunk IDs.
- Repository version tracking using Git commit SHA.
- Automatic reuse of unchanged repository indexes.
- Exponential backoff for embedding quota errors.
- LLM token budget management.
- Agent observability using LangSmith.
- REST API backend using FastAPI.
- Interactive Streamlit frontend with glassmorphism design.
- Response time tracking and downloadable analysis.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.13 |
| Large Language Model | Groq - GPT OSS 120B |
| Agent Orchestration | LangGraph |
| LLM Framework | LangChain |
| Tool Integration | Model Context Protocol |
| Embeddings | Google Gemini Embeddings |
| Vector Database | ChromaDB |
| Backend | FastAPI |
| Frontend | Streamlit |
| Repository Integration | GitHub REST API |
| Observability | LangSmith |
| HTTP Client | HTTPX |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]
    C --> D[LangGraph Agent]
    D --> E[Groq LLM - Tool Selection]
    E --> F{Tool Selection}

    F --> G[MCP Client]
    G --> H[MCP Server]
    H --> I[GitHub REST API]

    F --> J[RAG Tool]
    J --> K[Repository Version Check]
    K --> L[Repository Ingestion]
    L --> M[Document Chunking]
    M --> N[Google Embeddings]
    N --> O[ChromaDB]
    K -->|Unchanged Index| O
    O --> P[Semantic Retrieval]

    I --> Q[Token Budget Manager]
    P --> Q
    Q --> R[Groq LLM - Final Answer]
    R --> C
    C --> B

    D -. Execution Tracing .-> S[LangSmith]
```

## How It Works

1. The user provides a public GitHub repository URL
   and a natural language question.

2. FastAPI receives the request and invokes the LangGraph agent.

3. The LLM selects the appropriate MCP or RAG tools.

4. MCP tools retrieve repository information, file paths,
   and source file contents through the GitHub REST API.

5. For semantic search, the RAG pipeline checks the latest
   repository commit SHA.

6. New or modified repository content is chunked, embedded,
   and stored in ChromaDB.

7. Existing indexes are reused when the repository version
   and indexing configuration remain unchanged.

8. Retrieved information is processed within an estimated
   token budget.

9. The LLM generates a context-aware answer.

10. Streamlit displays the answer, while LangSmith records
    execution traces.

## MCP Tools

| Tool | Description |
|---|---|
| get_repository_info | Retrieves repository metadata |
| list_repository_files | Lists repository source files |
| read_repository_file | Retrieves source file content |

### Local RAG Tool

| Tool | Description |
|---|---|
| search_repository_code | Retrieves relevant code and documentation through semantic search |

## Project Structure

```text
github_repository_analysis_agent/
│
├── app/
│   ├── agents/
│   │   └── workflow.py
│   ├── api/
│   │   └── routes.py
│   ├── github/
│   │   └── client.py
│   ├── mcp_server/
│   │   └── server.py
│   ├── mcp_client/
│   │   └── client.py
│   ├── rag/
│   │   ├── pipeline.py
│   │   ├── tools.py
│   │   └── index_metadata.py
│   ├── schemas/
│   │   └── repository.py
│   └── main.py
│
├── frontend/
│   └── streamlit_app.py
│
├── data/
│   ├── chroma_db/
│   └── index_metadata.json
│
├── .env.example
├── .gitignore
├── requirements.txt
├── ARCHITECTURE.md
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.13
- Git
- GitHub API token
- Groq API key
- Google API key
- LangSmith API key (optional, for tracing)

### Create a Virtual Environment

```powershell
py -3.13 -m venv venv313
```

### Activate the Virtual Environment

```powershell
.\venv313\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file in the project root.

```env
GITHUB_TOKEN=your_github_token
GROQ_API_KEY=your_groq_api_key
GOOGLE_API_KEY=your_google_api_key

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=RepoLens-AI
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

Set `LANGSMITH_TRACING=false` if tracing is not required.

Never commit actual API keys to GitHub.

## Running the Application

### Start the FastAPI Backend

```powershell
python -m uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Swagger API Documentation:

http://127.0.0.1:8000/docs

### Start the Streamlit Frontend

Open another terminal, activate the virtual environment,
and run:

```powershell
python -m streamlit run frontend/streamlit_app.py
```

Frontend URL:

http://localhost:8501

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /health | Backend health check |
| POST | /ask | Repository analysis |

### Example API Request

```json
{
    "repo_url": "https://github.com/fastapi/fastapi",
    "question": "Explain the main features of this repository."
}
```

### Example API Response

```json
{
    "repository": "https://github.com/fastapi/fastapi",
    "answer": "Generated repository analysis..."
}
```

## Example Questions

- What is the primary programming language?
- Explain the architecture of this repository.
- Summarize the README file.
- List the important Python source files.
- What are the main features?
- How does the core implementation work?
- Explain the purpose of this repository.

## Performance Optimizations

### Intelligent File Selection

Prioritizes README files, application entry points,
core source files, configuration files, and documentation.

### Batch Processing

Processes document embeddings in smaller batches
to reduce large embedding requests.

### Incremental Indexing

Uses content-based chunk IDs to avoid regenerating
embeddings for unchanged chunks.

### Repository Version Tracking

Uses Git commit SHA to detect repository changes and
reuse existing indexes when appropriate.

### Token Management

Applies approximate token budgeting, duplicate result
removal, and output token limits.

### Exponential Backoff

Retries temporary embedding quota errors using
progressively increasing delays.

## Observability

LangSmith provides visibility into:

- LangGraph execution traces.
- LLM input and output.
- MCP and RAG tool execution.
- Token consumption.
- Retrieval latency.
- Error monitoring.

## Testing

The application has passed nine manual end-to-end checks:

- FastAPI backend startup.
- Streamlit frontend loading.
- Analyze Repository button.
- MCP-based repository analysis.
- RAG-based repository analysis.
- Existing repository index reuse.
- Automatic indexing of new repositories.
- Response time display.
- Downloadable analysis.

Additional indexing and token management features
were tested during development.

## Current Limitations

- Semantic indexing is limited to 10 selected files
  and 100 chunks per repository.
- The agent supports a single tool execution round
  with a maximum of three selected tool calls.
- API quotas may affect indexing and response latency.
- File selection is based on rule-based prioritization.
- Repository analysis is not exhaustive for large codebases.
- Token estimation is approximate.
- The application is designed primarily for local use
  and portfolio demonstration.
- Automated accuracy evaluation and production-scale
  concurrency are not yet implemented.

## Security Considerations

- API credentials are stored in environment variables.
- Repository content is treated as untrusted input.
- Tool responses are restricted before final generation.
- LangSmith tracing may transmit repository content
  and user questions to its cloud service.
- Generated answers should be verified against
  the original source code.

## Future Enhancements

- Controlled multi-step agent execution.
- Advanced code-aware retrieval.
- Automated RAG evaluation.
- Broader repository coverage.
- Production-ready concurrency management.
- Public cloud deployment.

## Author

**Sandeep Gandlakanna**

Aspiring AI and Agentic AI Engineer

## Project Status

Functional MVP - Core implementation completed.
