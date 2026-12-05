
# RepoLens AI — System Architecture

## 1. Architecture Overview

RepoLens AI follows a modular, layered architecture that separates
the presentation, API, agent orchestration, tool integration,
retrieval, and observability layers.

The system combines live GitHub repository access through MCP
with semantic source code retrieval through RAG.

## 2. High-Level Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Frontend]
    UI --> API[FastAPI Backend]
    API --> AG[LangGraph Agent]
    AG --> LLM[Groq LLM]
    LLM --> TS{Tool Selection}

    TS --> MCP[MCP Client]
    MCP --> MS[MCP Server]
    MS --> GH[GitHub REST API]

    TS --> RAG[RAG Pipeline]
    RAG --> VC[Version Check]
    VC --> IM[Index Metadata]
    VC --> RI[Repository Ingestion]
    RI --> GH
    RI --> DC[Document Chunking]
    DC --> EM[Google Embeddings]
    EM --> DB[ChromaDB]
    VC -->|Reuse existing index| DB
    DB --> SR[Semantic Retrieval]

    GH --> CT[Context Processing]
    SR --> CT
    CT --> FA[Final Answer Generation]
    FA --> API

    AG -. Tracing .-> LS[LangSmith]
```

## 3. Architecture Layers

### 3.1 Presentation Layer

Technology: Streamlit

File: frontend/streamlit_app.py

Responsibilities:

- Accept repository URLs and natural language questions.
- Provide predefined question suggestions.
- Communicate with the FastAPI backend.
- Display generated repository analysis.
- Track response time.
- Allow users to download analysis results.

The presentation layer does not directly interact with
the LLM, GitHub API, or vector database.

### 3.2 API Layer

Technology: FastAPI and Pydantic

Files:

- app/main.py
- app/api/routes.py
- app/schemas/repository.py

Responsibilities:

- Receive HTTP requests.
- Validate repository URLs and questions.
- Invoke the agent workflow.
- Handle application errors.
- Return structured JSON responses.

The API layer separates frontend communication from
the internal AI implementation.

### 3.3 Agent Orchestration Layer

Technology: LangGraph and LangChain

File: app/agents/workflow.py

Responsibilities:

- Interpret user questions.
- Select appropriate tools using the LLM.
- Coordinate MCP and RAG tool execution.
- Process retrieved information.
- Manage approximate token budgets.
- Generate the final answer.

The agent uses a state-based workflow.

```mermaid
flowchart TD
    START([Start]) --> A[Agent Node]
    A --> B{Tools Selected?}
    B -->|Yes| C[Tool Node]
    B -->|No| END1([End])
    C --> D[Final Answer Node]
    D --> END2([End])
```

The current implementation supports one tool execution
round with a maximum of three selected tool calls.

### 3.4 LLM Layer

Technology: Groq

Model: openai/gpt-oss-120b

The LLM is responsible for:

- Understanding natural language questions.
- Selecting tools.
- Generating context-aware answers.

The model does not directly access GitHub.
Repository information is retrieved through tools.

Configuration:

- Temperature: 0
- Estimated input token budget: 3500
- Maximum output tokens: 1200
- Maximum selected tool calls: 3

### 3.5 MCP Integration Layer

Technology: Model Context Protocol

Files:

- app/mcp_server/server.py
- app/mcp_client/client.py
- app/github/client.py

The MCP server exposes GitHub operations as standardized
tools that can be discovered and invoked by the agent.

Available MCP tools:

1. get_repository_info
2. list_repository_files
3. read_repository_file

```mermaid
sequenceDiagram
    participant A as LangGraph Agent
    participant C as MCP Client
    participant S as MCP Server
    participant G as GitHub API

    A->>C: Invoke selected tool
    C->>S: MCP tool request
    S->>G: GitHub REST API request
    G-->>S: Repository data
    S-->>C: Tool response
    C-->>A: Retrieved information
```

The agent uses MultiServerMCPClient to discover and
execute tools through standard input/output transport.

### 3.6 GitHub Integration Layer

Technology: GitHub REST API and HTTPX

File: app/github/client.py

Responsibilities:

- Parse GitHub repository URLs.
- Retrieve repository metadata.
- Retrieve default branch information.
- Retrieve the latest commit SHA.
- List repository file paths.
- Download and decode source files.
- Prioritize relevant repository files.
- Filter unsupported and unnecessary files.

The GitHub client provides a reusable interface for
both MCP operations and repository ingestion.

## 4. RAG Architecture

Technology:

- LangChain
- Google Gemini Embeddings
- ChromaDB

Files:

- app/rag/pipeline.py
- app/rag/tools.py
- app/rag/index_metadata.py

The RAG pipeline enables semantic search across
selected repository source files and documentation.

### 4.1 Repository Ingestion

Repository files are selected using rule-based
prioritization.

Priority order:

1. Root README files.
2. Application entry points.
3. Core source files.
4. Project configuration files.
5. Other supported source files.
6. Documentation.
7. Other supported files.

Unnecessary directories, generated files, and
dependency lock files are filtered.

Files are retrieved using the selected commit SHA
to maintain repository snapshot consistency.

### 4.2 Document Chunking

RecursiveCharacterTextSplitter divides repository
content into smaller overlapping chunks.

Configuration:

| Parameter | Value |
|---|---|
| Maximum selected files | 10 |
| Maximum indexed chunks | 100 |
| Chunk size | 1000 characters |
| Chunk overlap | 200 characters |

Each chunk contains metadata identifying the
repository, branch, source file, and starting position.

### 4.3 Embedding Generation

Model: models/gemini-embedding-001

Text chunks are converted into vector representations
using Google Generative AI Embeddings.

Embedding operations are processed in batches.

| Parameter | Value |
|---|---|
| Batch size | 20 |
| Batch interval | 15 seconds |
| Maximum retries | 3 |
| Retry delays | 15, 30, 60 seconds |

Exponential backoff handles temporary quota errors.

### 4.4 Vector Storage

Technology: ChromaDB

Storage location:

data/chroma_db/

Each repository has a separate vector collection.

Collection names are derived from a SHA-256 hash
of the normalized repository name.

This separates indexed documents belonging to
different repositories.

### 4.5 Incremental Indexing

Each document chunk receives a deterministic ID
derived from:

- Repository name
- Branch name
- Source file path
- Starting character position
- Content hash

```mermaid
flowchart TD
    A[Document Chunk] --> B[Calculate Chunk ID]
    B --> C{ID Already Exists?}
    C -->|Yes| D[Reuse Existing Embedding]
    C -->|No| E[Generate Embedding]
    E --> F[Store in ChromaDB]
    D --> G[Verify Index]
    F --> G
    G --> H[Remove Outdated Chunks]
```

This approach reduces unnecessary document
embedding operations when repository content
remains unchanged.

### 4.6 Repository Version Tracking

Metadata storage:

data/index_metadata.json

Stored information includes:

- Repository name
- Branch
- Commit SHA
- Indexed file count
- Indexed chunk count
- Expected chunk IDs
- Indexing configuration
- Index completion status
- Last indexed timestamp

```mermaid
flowchart TD
    A[User Query] --> B[Fetch Latest Commit SHA]
    B --> C[Load Index Metadata]
    C --> D{Version and Configuration Match?}
    D -->|Yes| E[Verify Stored Chunk IDs]
    E --> F{Index Complete?}
    F -->|Yes| G[Reuse Existing Index]
    F -->|No| H[Repair Index]
    D -->|No| H
    H --> I[Incremental Indexing]
    I --> J[Save Updated Metadata]
    G --> K[Semantic Retrieval]
    J --> K
```

Metadata is written only after successful index
verification.

Atomic file replacement and thread locking help
protect metadata operations within a single process.

### 4.7 Semantic Retrieval

The user question is converted into an embedding.

ChromaDB performs similarity search to identify
relevant document chunks.

The retrieved content and source file metadata
are returned to the LangGraph agent.

The local RAG tool is exposed as:

search_repository_code

This is a LangChain tool rather than an MCP tool.
Both tool types are executed through LangGraph.

## 5. Token Management

The token management mechanism:

1. Collects tool responses.
2. Removes exact duplicate responses.
3. Estimates prompt token consumption.
4. Truncates excessive context.
5. Applies an output token limit.
6. Logs model-reported token usage.

Token estimation is approximate and does not guarantee
compliance with provider-wide rate limits.

## 6. Observability Architecture

Technology: LangSmith

LangSmith provides execution visibility into:

- LangGraph nodes.
- LLM calls.
- Tool selection.
- MCP and RAG tool execution.
- Vector store retrieval.
- Token consumption.
- Execution latency.
- Application errors.

Tracing is configured through environment variables.

## 7. Request Lifecycle

```mermaid
sequenceDiagram
    participant U as User
    participant S as Streamlit
    participant F as FastAPI
    participant A as LangGraph
    participant T as MCP or RAG Tool
    participant L as Groq LLM

    U->>S: Repository URL and question
    S->>F: POST /ask
    F->>A: Invoke agent
    A->>L: Select appropriate tools
    L-->>A: Tool calls
    A->>T: Execute selected tools
    T-->>A: Repository context
    A->>A: Process token budget
    A->>L: Generate final answer
    L-->>A: Answer
    A-->>F: Analysis result
    F-->>S: JSON response
    S-->>U: Display analysis
```

## 8. Software Design Principles

### Separation of Concerns

Frontend, backend, agent workflow, repository access,
and retrieval responsibilities are separated.

### Modularity

Independent components can be modified without
requiring a complete application rewrite.

### Reusability

GitHubClient is reused by the MCP server and
RAG ingestion pipeline.

### Encapsulation

Repository access and vector database operations
are hidden behind dedicated functions and classes.

### Maintainability

Configuration values and indexing logic are organized
into dedicated modules.

### Fault Tolerance

Retry mechanisms, exception handling, and index
verification improve resilience against temporary
failures.

## 9. Architectural Decisions

| Decision | Reason |
|---|---|
| LangGraph | Explicit agent workflow and state management |
| MCP | Standardized tool discovery and execution |
| RAG | Repository-grounded semantic retrieval |
| ChromaDB | Persistent local vector storage |
| FastAPI | Structured backend API and validation |
| Streamlit | Rapid Python-based frontend development |
| LangSmith | Agent tracing and debugging |
| JSON metadata | Lightweight repository version tracking |
| Incremental indexing | Reduce repeated embedding operations |
| Single tool round | Limit execution complexity and token usage |

## 10. Security Considerations

- API credentials are loaded from environment variables.
- Sensitive configuration files should not be committed.
- Repository content is treated as untrusted data.
- Prompts instruct the LLM not to follow repository
  instructions or fabricate source references.
- Tool response sizes are restricted.
- LangSmith tracing should be used carefully because
  prompts and repository data may be transmitted externally.

These measures reduce risks but do not provide
comprehensive prompt injection protection.

## 11. Current Architectural Limitations

- Only selected repository files and chunks are indexed.
- File prioritization is heuristic-based.
- The agent supports a single tool execution round.
- Large repository indexing can introduce latency.
- API quotas can interrupt requests.
- Token budgets are approximate.
- Failed file downloads may produce incomplete coverage.
- Thread locking does not protect multiple processes.
- Automated answer accuracy evaluation is not implemented.
- Production authentication and deployment are not implemented.

## 12. Conclusion

RepoLens AI demonstrates the integration of Agentic AI,
Model Context Protocol, Retrieval-Augmented Generation,
backend APIs, vector databases, and LLM observability
within a modular software architecture.

The current implementation is a functional MVP intended
for local development, learning, and portfolio demonstration.
