<a name="top"></a>
<p align="center"><img src="frontend/public/favicon.svg" width="72" height="72" alt="RepoLens logo"></p>
<h1 align="center">RepoLens</h1>
<p align="center"><strong>Intelligent Codebase Understanding Engine</strong></p>
<p align="center">Turn a repository into a workspace where developers can ask questions, inspect cited code and follow imports across files.</p>
<p align="center"><a href="https://repolens-black.vercel.app"><strong>Open live demo</strong></a> · <a href="https://github.com/Namansingh3264/RepoLenss">GitHub repository</a></p>

![React](https://img.shields.io/badge/React-frontend-20232a)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-087e76)
![Python](https://img.shields.io/badge/Python-language-3776ab)
![RAG](https://img.shields.io/badge/RAG-codebase_understanding-7c3aed)
![Groq](https://img.shields.io/badge/Groq-LLM_inference-f55036)
![GPT-OSS](https://img.shields.io/badge/GPT--OSS--20B-LLM-412991)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector_database-ff6b35)
![ONNX Runtime](https://img.shields.io/badge/ONNX_Runtime-CPU_inference-51419b)
![BM25 + RRF](https://img.shields.io/badge/BM25_+_RRF-hybrid_retrieval-7c3aed)
![Tree-Sitter](https://img.shields.io/badge/Tree--Sitter-AST_parsing-2563eb)
![GSAP](https://img.shields.io/badge/GSAP-animations-88ce02)
![Supabase](https://img.shields.io/badge/Supabase-persistent_storage-3fcf8e)
![Docker](https://img.shields.io/badge/Docker-containerization-2496ed)
![Vercel](https://img.shields.io/badge/Vercel-frontend_hosting-000000)
![Render](https://img.shields.io/badge/Render-backend_hosting-46e3b7)

## Table of contents

| Explore the product | Follow the implementation | Run and evaluate |
| --- | --- | --- |
| [Project overview](#project-overview) | [System architecture](#system-architecture) | [Local development setup](#local-development-setup) |
| [Product preview](#product-preview) | [Repository ingestion pipeline](#repository-ingestion-pipeline) | [API documentation](#api-documentation) |
| [Key features](#key-features) | [Retrieval-augmented generation](#retrieval-augmented-generation) | [Engineering challenges and solutions](#engineering-challenges-and-solutions) |
| [Core application modules](#core-application-modules) | [Hybrid retrieval](#hybrid-retrieval) | [Testing and evaluation](#testing-and-evaluation) |
| [Performance optimization](#performance-optimization) | [Database and persistence](#database-and-persistence) | [Deployment architecture](#deployment-architecture) |
| [Technology stack](#technology-stack) | [Project structure](#project-structure) | [Current limitations and roadmap](#current-limitations-and-roadmap) · [Maintainer and license](#maintainer-and-license) |

## Project overview

On a new project, finding the database configuration is one task. Understanding when it runs, which modules use it and whether the project includes migration code takes more investigation. RepoLens brings those questions into one place.

Connect a public GitHub repository or upload a ZIP. RepoLens indexes passages of source with their file paths and line numbers. When you ask a question, it retrieves relevant passages and gives them to a language model as evidence. Open a citation to check the explanation, follow imports in the graph, or generate an onboarding document from the repository inventory.

**First visit:** Create an account, add a small repository and wait for **Ready**. Ask about one named function. Open its citation before asking a follow-up.

## Product preview

![RepoLens landing page](docs/images/landing.png)

| Read the evidence | Trace a dependency |
| :---: | :---: |
| ![Syntax-highlighted source citation viewer](docs/images/citation-viewer.png) | ![Interactive repository architecture graph](docs/images/architecture.png) |
| Open the file behind a chat citation and inspect the surrounding lines. | Explore the imports RepoLens resolved between indexed files. |

## Key features

| Capability | What it does |
| --- | --- |
| Repository ingestion | Accepts public GitHub URLs and local ZIP uploads, validates archives and reports indexing progress, chunk counts and elapsed time. |
| Code indexing | Tree-Sitter splits supported languages at syntax boundaries. The cloud worker batches quantized ONNX embeddings and caches vectors for unchanged chunks. |
| Hybrid search | Combines semantic vector search in ChromaDB with BM25 keyword matches using Reciprocal Rank Fusion (RRF). |
| Conversational chat | Uses recent session context for follow-ups and returns source citations with exact line ranges in a syntax-highlighted viewer. |
| Onboarding | Visualizes resolved file dependencies and drafts a Markdown README from the indexed inventory. |
| Evaluation | Compares retrieval against expected files and saves benchmark results for later inspection. |
| Workspace and privacy | Authenticated users manage their own repositories and chat history. Groq consent is remembered per account and repository in the current browser and can be revoked in **Profile & Settings**. |
| Interface | Responsive layouts, GSAP animations and reduced-motion support accommodate desktop and mobile use. |

## System architecture

```mermaid
flowchart TD
    B["Browser"] --> UI["React workspace on Vercel"]
    UI --> A["FastAPI: authenticate and check ownership"]
    subgraph Worker["Render worker"]
        A --> I["Repository ingestion"]
        I --> P["Tree-Sitter and line chunker"]
        P --> E["ONNX embedding engine"]
        E --> V["ChromaDB"]
        P --> K["BM25 index"]
        A --> Q["Chat and retrieval"]
        Q --> V
        Q --> K
        V --> R["Rank fusion and context selection"]
        K --> R
        C["Citation validation"] --> S["Stream answer to client"]
    end
    R --> G["Groq inference"]
    G --> C
    A --> DB["Supabase PostgreSQL: accounts and workspace records"]
    I --> SP["Source and index snapshot parts in PostgreSQL"]
```

The client shares one authenticated API across Chat, Architecture, Benchmarks and Docs. Source coordinates travel with each searchable passage, so retrieval, the answer and the viewer can refer to the same lines.

## Repository ingestion pipeline

```mermaid
flowchart TD
    G["GitHub URL"] --> V["Validate input and archive limits"]
    Z["ZIP upload"] --> V
    V --> X["Extract safely and filter files"]
    X --> P["Parse syntax or use overlapping line windows"]
    P --> F["Collect chunks, imports and file metadata"]
    F --> L{"Cached vector?"}
    L -->|Hit| D["Insert vectors and source ranges in Chroma"]
    L -->|Miss| O["Embed a bounded ONNX batch"]
    O --> D
    D --> K["Build BM25 from chunk text"]
    K --> S["Cloud: persist index snapshot"]
    S --> R["Commit ready status and file counts"]
```

The cloud worker saves the input archive for recovery. Selected generated files, such as npm lockfiles, remain viewable while skipping embedding work. The status endpoint exposes progress as batches finish and while the vector snapshot is being saved.

## Retrieval-augmented generation

RAG gives the model a small set of source passages at question time. Retrieval chooses what it can read, generation explains it, and validation checks that the cited locations belong to the supplied evidence.

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant UI as Browser
    participant API as FastAPI
    participant DB as Workspace database
    participant R as Retrieval engine
    participant G as Groq
    Dev->>UI: Ask a question in a chat session
    UI->>API: Request a stream
    opt External processing requires permission
        API-->>UI: Disclose destination
        UI->>API: Retry only with remembered or new consent
    end
    API->>DB: Verify identity and session ownership, save question
    API->>DB: Read recent turns for a follow-up
    API->>R: Search this repository
    R->>R: Embed query, search vectors and run BM25
    R->>R: Fuse ranks and select bounded excerpts
    R-->>API: Evidence with paths and line ranges
    API-->>UI: Stream citation previews
    API->>G: Send question and numbered excerpts
    G-->>API: Return generated paragraphs
    API->>API: Resolve evidence IDs and validate citations
    API-->>UI: Stream supported text and identify gaps
    API->>DB: Save answer and citations
    API-->>UI: Signal completion
```

A compound question can have a partial answer. For example, a connection routine can show how MongoDB connects while providing no evidence about migrations. The backend can report that gap, retry an invalid response once under tighter instructions, or return labeled source evidence. Local excerpt mode works without a model-provider credential.

## Hybrid retrieval

```mermaid
flowchart LR
    Q["Question"] --> D["Vector search: similar meaning"]
    Q --> K["BM25: matching terms"]
    D --> F["Fuse chunk ranks"]
    K --> F
    F --> W["Adjust for symbols, paths and query intent"]
    W --> C["Select relevant excerpts across files"]
```

Embeddings help match a question like *“Where is the connection opened?”* to code with different wording. BM25 helps when spelling matters, as with a class, function or package name. Each list contributes **`1 / (60 + rank)`** to a chunk's RRF score, starting at rank one. A chunk found by both receives both contributions. The backend then favors relevant implementation symbols or manifests and reduces irrelevant generated-file matches before building the prompt.

## Database and persistence

The diagram shows selected real columns. Arrows follow foreign keys. Both source and vector snapshots use the same `snapshot_parts` table.

```mermaid
erDiagram
    users ||--o{ repositories : owns
    users ||--o{ chat_sessions : owns
    repositories ||--o{ repo_files : contains
    repositories ||--o{ chat_sessions : groups
    chat_sessions ||--o{ chat_messages : contains
    repositories ||--o{ evaluation_runs : evaluates
    evaluation_runs ||--o{ evaluation_results : records
    repositories ||--o{ snapshot_parts : preserves
    users {
        string id PK
        string email
    }
    repositories {
        string id PK
        string user_id FK
        string status
    }
    repo_files {
        string id PK
        string repo_id FK
        string file_path
    }
    chat_sessions {
        string id PK
        string repo_id FK
        string user_id FK
    }
    chat_messages {
        string id PK
        string session_id FK
        text content
        json citations
    }
    evaluation_runs {
        string id PK
        string repo_id FK
        float mrr_score
    }
    evaluation_results {
        string id PK
        string run_id FK
        json expected_files
        json retrieved_files
    }
    snapshot_parts {
        string repo_id PK, FK
        string kind PK
        int part PK
        binary payload
    }
```

Local development uses SQLite plus directories for source and Chroma. In production, the private Supabase PostgreSQL schema holds relational records, original source archive parts and compressed index batches. After Render replaces a worker, RepoLens can restore the bytes and vectors on demand and rebuild BM25 from stored chunks. Snapshots consume the database quota; this deployment uses no separate object-storage bucket.

## Core application modules

| Module | When to use it | Result |
| --- | --- | --- |
| Chat | You have a concrete question about behavior. | An explanation with clickable evidence, or an indication of what the retrieved code cannot establish. |
| Architecture | You need to trace which file imports another. | An interactive map of the statically resolved dependencies. |
| Benchmarks | You know which files a search should find. | Ranked paths, precision at five, mean reciprocal rank and retrieval latency. |
| Docs | You need a first draft for onboarding. | Copyable Markdown generated from inventory; an inventory summary is available if generation fails. |

## Performance optimization

The cloud worker reuses its loaded quantized MiniLM model, groups inputs of similar length to reduce padding, and limits each ONNX batch by token count. A bounded process-local cache keys vectors by repository, model and content digest.

| Environment | Fresh index before | Fresh index after |
| --- | ---: | ---: |
| Controlled Linux container, one CPU, 512 MiB, no swap | 36.92 s | 14.89 s |
| Render Free | 347.67 s | 162.87 s |

Both used the same Paarley ZIP at revision `5b4898a`. Excluding selected generated assets reduced the input from **816 to 485 chunks**. With the input held at 485 chunks, controlled embedding time fell from **15.22 s to 12.85 s**. The controlled test used a local SQLite snapshot sink.

Fresh indexing on Render took **53.2% less time**. A separate **warm reindex** took **21.42 s** with **485/485 cache hits**. These are single-workload measurements; repository composition, worker state and storage latency affect the result. [Recorded timings and test conditions](DEVELOPMENT_PROGRESS.md)

## Technology stack

| Category | Technology | Purpose |
| --- | --- | --- |
| Frontend | React, Vite | Build and serve the interactive workspace. |
| Styling and motion | Tailwind CSS, GSAP | Responsive layouts and motion with reduced-motion support. |
| Backend and API | Python, FastAPI | Coordinate indexing jobs, enforce access and stream chat with server-sent events. |
| Code parsing | Tree-Sitter | Find syntax boundaries for code chunks. |
| Embedding inference | MiniLM, ONNX Runtime | Produce vector representations on a memory-constrained CPU worker. |
| Search | ChromaDB, BM25, RRF | Store semantic vectors, match exact terms and combine ranked results. |
| LLM inference | Groq, GPT-OSS-20B | Generate hosted answers from selected evidence. Gemini and Ollama are alternative integrations. |
| Database | SQLAlchemy, SQLite, Supabase PostgreSQL | Store ownership, history, evaluation runs and cloud recovery data. |
| Dependency visualization | React Flow | Display files and resolved import edges. |
| Containers and hosting | Docker Compose, Vercel, Render | Run the local stack together and deploy the frontend and backend separately. |
| Testing | pytest, Playwright, HTTPX | Exercise backend behavior, browser workflows and live API streams. |

## Project structure

```text
backend/
  main.py                       FastAPI entry point
  app/api/                      Auth, repository, chat, graph and evaluation routes
  app/models/                   Account, repository, chat and evaluation tables
  app/onnx_minilm.py            Quantized embedding inference
  app/services/
    git_service.py              Repository download and archive handling
    parser_service.py           Chunking and import extraction
    rag_service.py              Retrieval, context selection and citation checks
    vector_service.py           Vector indexing, caching and search
    bm25_service.py             Sparse keyword index
    llm_provider.py             Model-provider integrations
    graph_service.py            Import graph and README generation
    eval_service.py             Retrieval evaluation
    cloud_snapshots.py          Persistent snapshot parts and restoration
  tests/                        Unit, browser, capacity and live checks
frontend/src/
  pages/                        Chat, architecture, benchmarks and docs screens
  components/                   Source viewer, chat controls, graph and settings
  services/                     API requests, streaming and consent
docs/images/                    Committed application screenshots
docker-compose.yml              Local frontend, API and volume configuration
render.yaml                     Cloud worker configuration
```

## Local development setup

Use **Windows Command Prompt**, Git, Python 3.11 and Node.js 20 or newer. Allow internet access for the first model download. For Docker, start Docker Desktop with Linux containers.

**1. Clone and prepare the backend.** The last command creates an ignored local configuration with a random signing key on a fresh checkout. Keep that key across restarts.

```bat
git clone https://github.com/Namansingh3264/RepoLenss.git
cd RepoLenss
cd backend
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
if not exist .env .venv\Scripts\python.exe -c "from pathlib import Path; import secrets; p=Path('.env.example'); Path('.env').write_text(p.read_text().replace('SECRET_KEY=', 'SECRET_KEY='+secrets.token_urlsafe(48), 1))"
.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

**2. Start the frontend.** Open a second CMD window at the cloned repository root.

```bat
cd frontend
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`. Vite forwards local API requests to port 8000. The interactive API explorer is at `http://127.0.0.1:8000/docs`.

**3. Choose a provider.** The backend template starts in credential-free local excerpt mode. For Groq-generated answers, edit `backend\.env`, select `groq` as `LLM_PROVIDER`, supply your own key in `GROQ_API_KEY`, choose a supported `GROQ_MODEL` and restart the backend. Native setup uses the configured SentenceTransformer model; the cloud image packages the ONNX model.

| Configuration | Where and why |
| --- | --- |
| `SECRET_KEY`, `ALLOWED_ORIGINS` | Backend signing secret and exact allowed browser origins. |
| `DATABASE_URL`, `STORAGE_DIR`, `CHROMA_PERSIST_DIR` | Local database URL, source directory and vector directory. Retain the template defaults for a first run. |
| `EMBEDDING_MODEL_NAME`, `REMOTE_EMBEDDINGS` | Model identifier or local path and optional remote-embedding switch. |
| `SUPABASE_DB_URL` | Private session-pooler URI for a cloud worker. |
| `VITE_API_URL` | Public frontend build input for the API base including `/api`. Provider keys belong only on the backend. |

[Backend environment template](backend/.env.example) · [Frontend environment template](frontend/.env.example)

**Docker alternative.** From the repository root, prepare `backend\.env` as above, then run `docker compose up --build`. Open `http://127.0.0.1:8080`. Nginx proxies API streams and Compose mounts `backend/data`. The container and native configurations use separate default database and index paths.

**Run the existing unit tests** from `backend` using `.venv\Scripts\python.exe -m pytest`. Live workflows require running services and a disposable test database.

## API documentation

<details>
<summary><strong>Endpoint reference</strong> · expand to see routes and access requirements</summary>

Protected routes use a bearer token. RepoLens checks ownership of the requested repository or session. The login endpoint accepts form fields; ZIP upload uses multipart form data.

| Method | Endpoint | Purpose | Authentication |
| --- | --- | --- | --- |
| GET | `/` | API entry point | Public |
| GET | `/health` | Health and configured provider/model information | Public |
| POST | `/api/auth/signup` | Register | Public |
| POST | `/api/auth/login` | Obtain an access token | Public |
| GET | `/api/auth/me` | Read current account | Bearer |
| GET | `/api/repos` | List repositories | Bearer |
| POST | `/api/repos/index-github` | Index a public repository | Bearer |
| POST | `/api/repos/upload-zip` | Index an uploaded archive | Bearer |
| GET | `/api/repos/{repo_id}/status` | Read indexing progress | Bearer |
| POST | `/api/repos/{repo_id}/reindex` | Start a fresh indexing job | Bearer |
| DELETE | `/api/repos/{repo_id}` | Delete an owned repository | Bearer |
| GET | `/api/repos/{repo_id}/tree` | Read the file tree | Bearer |
| GET | `/api/repos/{repo_id}/file` | Read source using the `path` query parameter | Bearer |
| POST | `/api/repos/{repo_id}/explain-symbol` | Explain selected source | Bearer |
| GET | `/api/chat/{repo_id}/sessions` | List chat sessions | Bearer |
| POST | `/api/chat/{repo_id}/sessions` | Create a chat session | Bearer |
| GET | `/api/chat/sessions/{session_id}/messages` | Read chat history | Bearer |
| POST | `/api/chat/sessions/{session_id}/stream` | Submit a question and stream events | Bearer |
| DELETE | `/api/chat/sessions/{session_id}` | Delete a session | Bearer |
| GET | `/api/repos/{repo_id}/graph` | Fetch graph nodes and edges | Bearer |
| POST | `/api/repos/{repo_id}/eval/run` | Evaluate labeled queries | Bearer |
| GET | `/api/repos/{repo_id}/eval/history` | List saved evaluations | Bearer |
| POST | `/api/repos/{repo_id}/generate-readme` | Generate documentation | Bearer |

</details>

## Engineering challenges and solutions

| Challenge | Solution | Impact |
| --- | --- | --- |
| Fit embedding inference into 512 MiB | Quantized ONNX weights, bounded batches and model reuse | The optimized controlled Paarley run peaked at 244.1 MiB. |
| Slow indexing and repeated work | Filter generated inputs and reuse cached vectors | Fresh and warm timings are reported separately above. |
| Cloud restarts discard local files | Save source and vector batches in private PostgreSQL tables | A replacement worker recovered the original source and cited it again. |
| Search returns a README instead of the named function | Combine semantic and lexical results, boost implementation matches and diversify context | Chat can cite a function body alongside explanatory prose. |
| Groq omits citation IDs or answers only half a question | Validate ranges, check exception claims, retry rejected prose and track unsupported topics separately | Supported explanations can survive a partial answer. |
| External generation repeatedly asks for permission | Remember the Groq decision for the account and repository on that browser | Users can continue a conversation and revoke access in settings. |

## Testing and evaluation

| Evidence | What it checks |
| --- | --- |
| [Backend tests and probes](backend/tests) | Ingestion limits, ownership and user isolation, AST chunking, retrieval, citation checks, provider protocols and indexing behavior. |
| [Browser workflow](backend/tests/browser_workflow.py) | Signup, repository upload, chat, graph, benchmarks and responsive workspace flows. |
| [Cloud restart smoke test](backend/tests/cloud_restart_smoke.py) | Logs in before and after worker replacement, reads previous chat and exact source, and checks a streamed answer and citation. |
| [Development record](DEVELOPMENT_PROGRESS.md) | Records the historical 21-test regression, Docker workflows, embedding measurements and production checks. The public restart test recovered the cited lines in `fees.py`; a separate public GitHub ingest indexed nine files from SampleProject. |

**What the benchmark measures.** For each labeled question, precision at five counts retrieved chunk slots whose file path matches an expected file and divides by five. Reciprocal rank is one divided by the position of the first expected file, or zero for a miss. RepoLens averages these scores across queries and records mean retrieval latency.

In the indexing comparison, the expected file appeared in the top five for two of three Paarley queries both before and after optimization, while MRR fell from **0.40 to 0.25**. A later production replay after ranking changes put the expected file first on all three queries. Three labeled queries can expose a ranking regression; they cannot establish general answer accuracy.

## Deployment architecture

```mermaid
flowchart TD
    GH["GitHub: Namansingh3264/RepoLenss"]
    GH --> V["Vercel Hobby: React frontend"]
    GH --> R["Render Free: FastAPI and ONNX"]
    V -->|"API routing"| R
    R --> PG["Supabase Free: PostgreSQL and snapshots"]
    R --> G["Groq Free: GPT-OSS-20B inference"]
```

[Production frontend](https://repolens-black.vercel.app) · [Backend health endpoint](https://repolens-api-dadh.onrender.com/health)

The project recorded **zero deployment expenditure** using the existing free-tier services. Vercel serves the client, Render performs retrieval and indexing, Supabase retains private data across restarts, and Groq supplies generation within its usage allowance.

## Current limitations and roadmap

| Current limitation | Possible next step |
| --- | --- |
| Render Free can sleep. Worker memory and the Supabase database quota constrain capacity. | Measure cold starts and storage growth across repositories of different sizes. |
| Archive validation caps ZIPs at 50 MiB, expanded content at 150 MiB and entries at 5,000. | Evaluate larger inputs under controlled resource budgets before considering higher limits. |
| Groq rate limits and availability affect live generation. Answers can be incomplete or contain interpretation errors even with valid citations. | Extend evaluation with labeled partial and unanswerable questions. |
| Retrieval varies by repository, and the graph shows only imports that can be resolved statically. | Broaden retrieval and graph fixtures across languages and project layouts. |

The right column describes proposed evaluation work.

## Maintainer and license

**Naman Singh** · [@Namansingh3264 on GitHub](https://github.com/Namansingh3264)

RepoLens is derived from Code_Chat_AI. The [MIT license](LICENSE) retains the original copyright notice.

[Back to top ↑](#top)
