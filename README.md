# RepoLens

![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![RAG](https://img.shields.io/badge/RAG-Retrieval_Augmented_Generation-8B5CF6?style=for-the-badge)
![Groq](https://img.shields.io/badge/Groq-GPT_OSS_20B-F55036?style=for-the-badge)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_Search-FF6B35?style=for-the-badge)
![ONNX](https://img.shields.io/badge/ONNX-Runtime-51419B?style=for-the-badge&logo=onnx)
![BM25](https://img.shields.io/badge/BM25_+_RRF-Hybrid_Retrieval-7C3AED?style=for-the-badge)
![Tree Sitter](https://img.shields.io/badge/Tree_Sitter-AST_Parsing-2563EB?style=for-the-badge)
![GSAP](https://img.shields.io/badge/GSAP-88CE02?style=for-the-badge&logo=gsap&logoColor=black)
![Supabase](https://img.shields.io/badge/Supabase-3FCF8E?style=for-the-badge&logo=supabase&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)
![Render](https://img.shields.io/badge/Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)

# RepoLens — Intelligent Codebase Understanding Engine

RepoLens is an AI-powered codebase analysis platform that helps developers explore, understand, and navigate unfamiliar software repositories through natural language.

Powered by Retrieval-Augmented Generation (RAG), it transforms GitHub repositories and local codebases into interactive knowledge workspaces, enabling developers to ask technical questions, receive detailed explanations with precise source-code citations, visualize dependencies, evaluate retrieval performance, and generate automated documentation.

By combining AST-based code parsing, semantic search, hybrid retrieval, and large language models, RepoLens simplifies code comprehension, developer onboarding, and architectural exploration.

[Open the live demo](https://repolens-black.vercel.app) · [Browse the source](https://github.com/Namansingh3264/RepoLenss) · [Read the engineering log](DEVELOPMENT_PROGRESS.md)

![RepoLens landing page](docs/images/landing.png)

## Try it in five minutes

Create an account, connect a small public repository or upload a source ZIP, and wait for **Ready**. Ask about a named function, open a citation, then ask a follow-up in the same chat. For example, on MarkupSafe, try *“How does escape handle an object with __html__?”*

| Workspace | What you can do |
| --- | --- |
| **Chat** | Ask about implementation details, continue a conversation and open syntax-highlighted source at a cited line range. The browser can remember Groq consent per account and repository. Revoke it in **Profile & Settings**. |
| **Architecture** | Explore files as nodes and resolved imports as edges. Follow a dependency from one module to another. |
| **Benchmarks** | Pair a question with the files you expect search to find. Inspect the top five results, precision, mean reciprocal rank and latency. Runs are saved for comparison. |
| **Automated Documentation** | Generate and copy a Markdown README draft from the indexed inventory. If generation is unavailable, the Docs workspace produces a file and language summary. Review generated setup instructions before using them. |

| Inspect a citation | Explore imports |
| :---: | :---: |
| ![Source viewer opened at a cited line range](docs/images/citation-viewer.png) | ![Interactive repository import graph](docs/images/architecture.png) |

## System architecture

```mermaid
flowchart LR
    UI["Browser workspace"] --> API["Authenticated FastAPI routes"]
    subgraph Services
        I["Indexing"]
        Q["Chat and retrieval"]
        G["Graph, benchmarks and docs"]
    end
    API --> I
    API --> Q
    API --> G
    I --> DB["Repository records and file inventory"]
    I --> IDX["Chroma vectors and BM25 index"]
    Q --> IDX
    Q --> DB
    G --> DB
    G --> IDX
    Q --> LLM["Configured model provider"]
```

| Layer | Technology and purpose |
| --- | --- |
| Browser | React and Vite build the workspace. React Flow displays module relationships, GSAP animates transitions, and a service worker caches the application shell. |
| API and accounts | FastAPI exposes repository-scoped routes and streams chat over server-sent events (SSE). JWTs authenticate requests. SQLAlchemy manages accounts, repository ownership, chats and evaluation records. |
| Code understanding | Tree-Sitter finds syntax boundaries in supported languages. Import resolution supplies graph edges. MiniLM encodes chunks into vectors; the cloud image runs a quantized model on CPU with ONNX Runtime. |
| Search | ChromaDB stores dense vectors for similarity search. BM25 ranks lexical matches, which are especially useful for identifiers. |
| Generation | The hosted backend uses Groq with `openai/gpt-oss-20b`. Gemini and Ollama integrations are available. Credential-free local mode streams retrieved source excerpts. |

## From repository to searchable chunks

A *chunk* is a passage of code stored with its path and line range. These coordinates connect search results back to the source viewer.

```mermaid
flowchart TD
    GH["Public GitHub snapshot"] --> V["Validate input and enforce size limits"]
    ZIP["Local ZIP upload"] --> V
    V --> F["Extract safely and inventory eligible files"]
    F --> P["Parse source and collect imports"]
    P --> C["Split by syntax or overlapping line windows"]
    C --> E["Reuse cached vectors or embed batches"]
    E --> D["Store vectors and source ranges in Chroma"]
    C --> B["Build BM25 from the same passages"]
    D --> R["Publish ready status after persistence"]
    B --> R
```

Indexing reports processed chunks, total chunks, elapsed time and phase timings. Selected generated assets, including npm lockfiles, remain viewable without consuming embedding time. Dependency questions favor declarations in package manifests.

## How a question becomes an answer

Retrieval-augmented generation (RAG) gives the model excerpts from the selected repository at question time. This lets the reader check the evidence for each explanation.

```mermaid
flowchart TD
    Q["Question in an owned chat session"] --> H["Resolve follow-ups using recent session context"]
    H --> V["Dense similarity search"]
    H --> K["BM25 keyword search"]
    V --> R["Fuse ranks and prioritize relevant files or symbols"]
    K --> R
    R --> S["Select diverse excerpts and bound their line ranges"]
    S --> UI["Stream citation previews"]
    S --> M["Generate from numbered source excerpts"]
    M --> C["Resolve evidence IDs and validate cited ranges"]
    C --> A["Stream supported explanations and identify gaps"]
    S --> L["Local mode: stream labeled excerpts"]
    A --> DB["Save response and citations in chat history"]
    L --> DB
```

**Hybrid retrieval.** Dense search can find related ideas with different wording. BM25 can find an exact function name that semantic search ranks poorly. Reciprocal rank fusion (RRF) combines the two ordered lists. A chunk at rank `r` contributes `1 / (60 + r)` from that list, with ranks starting at one. A chunk found by both receives both contributions. The backend then adjusts for explicit filenames and symbols, relevant manifests and generated assets before selecting context.

**Grounding.** The model cites excerpt IDs such as `[S1]`. RepoLens resolves those IDs to file paths and line ranges and checks them against the text actually shown to the model. An invalid answer can receive one constrained retry. When only part of a question is supported, chat can explain that part and identify the gap. A valid citation establishes a source location; readers should still check the interpretation.

## Indexing performance

The worker reuses its loaded model. It groups inputs of similar length to reduce padding and bounds each ONNX batch by token count. A bounded in-memory cache keys vectors by repository, embedding model and content digest, so a warm reindex can reuse unchanged chunks without sharing entries between repositories.

**Controlled Paarley run.** All three rows used the same ZIP at revision `5b4898a`, one CPU, 512 MiB RAM, no swap, a fresh process and a local SQLite snapshot sink. Times are seconds.

| Worker | Chunks | Model init | Embedding | Chroma insert | Index snapshot | End to end |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 816 | 0.20 | 33.38 | 1.05 | 0.56 | **36.92** |
| Original, generated assets excluded | 485 | 0.16 | 15.22 | 0.59 | 0.19 | **17.67** |
| Optimized, same exclusion | 485 | 0.24 | 12.85 | 0.56 | 0.23 | **14.89** |

Total indexing time fell **59.7%** with both changes. On the same 485 chunks, embedding time fell **15.6%**. The optimized process peaked at **244.1 MiB**. Total time includes work outside the four timed phases.

On Render Free, the same ZIP took **347.67 s before** and **162.87 s after**. One warm reindex took **21.42 s**, with **485/485 cache hits**. These are individual measurements on one project. The original three-query quality check still found the expected file in the top five for two queries, while mean reciprocal rank fell from **0.40 to 0.25**. A later production replay after retrieval changes ranked the expected file first for all three. This small benchmark measures retrieval order; it does not measure answer accuracy. [Benchmark record and conditions](DEVELOPMENT_PROGRESS.md)

## Storage and deployment

```mermaid
flowchart LR
    B["Browser"] --> V["Vercel Hobby: React frontend"]
    B --> API["Render Free: FastAPI worker"]
    V -->|"API rewrite"| API
    API --> W["Worker disk: source and Chroma"]
    API --> PG["Supabase Free: private PostgreSQL schema"]
    PG -->|"Restore source and stored vectors"| W
    API -->|"Approved external generation"| GROQ["Groq"]
```

**Locally**, SQLite holds relational records; the filesystem holds source and Chroma collections. **In production**, Supabase PostgreSQL holds accounts, sessions, messages, inventory and evaluation runs. The same private schema stores original source archives in parts and compressed index batches containing existing vectors. Render restores source and Chroma on demand after its ephemeral disk is replaced. BM25 can be rebuilt from stored chunks. These snapshots consume database storage. A production restart check recovered prior chat, exact source bytes and a cited answer. [Backend health](https://repolens-api-dadh.onrender.com/health)

## Run locally

### Windows with PowerShell

Install Python 3.11 and Node.js 20 or newer. From the repository root, run the following in the first terminal. The first embedding-model download needs internet access.

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) {
    .\.venv\Scripts\python.exe -c "from pathlib import Path; import secrets; Path('.env').write_text(Path('.env.example').read_text().replace('SECRET_KEY=', 'SECRET_KEY='+secrets.token_urlsafe(48), 1))"
}
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

In a second terminal, starting at the repository root:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`. The local API explorer is at `http://127.0.0.1:8000/docs`.

### Docker Compose

From the repository root, create `backend/.env` from the example and set a private signing key of at least 32 characters. Keep the same key across restarts. With Docker running:

```powershell
docker compose up --build
```

Open `http://127.0.0.1:8080`. Nginx serves the frontend and proxies API streams. Compose mounts `backend/data` for persistence and exposes the API on loopback port 8001 by default. Native Windows and Compose use separate default database and index paths.

### Environment configuration

Start with the [backend template](backend/.env.example) and [frontend template](frontend/.env.example). The values below are placeholders. Only the backend should receive credentials.

| Setting | What to configure |
| --- | --- |
| `SECRET_KEY`, `ALLOWED_ORIGINS` | A stable signing secret and the exact browser origins allowed to call the API. |
| `DATABASE_URL`, `STORAGE_DIR`, `CHROMA_PERSIST_DIR` | Local relational database URL, source directory and vector directory. The template supplies working development defaults. |
| `EMBEDDING_MODEL_NAME`, `REMOTE_EMBEDDINGS` | Local model identifier or path. Leave remote embeddings disabled for local inference. |
| `LLM_PROVIDER`, `GROQ_API_KEY`, `GROQ_MODEL` | For Groq generation, select the provider and supply its key and model on the backend. Local excerpt mode needs no provider key. |
| `GEMINI_API_KEY`, `GEMINI_MODEL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL` | Configure only the alternative provider you use. |
| `SUPABASE_DB_URL` | Private PostgreSQL session-pooler connection for the cloud worker. |
| `VITE_API_URL` | Public API base including `/api`. Defaults to the same-origin route locally. |

```dotenv
# backend/.env — optional Groq configuration
LLM_PROVIDER=<provider-name>
GROQ_API_KEY=<your-private-provider-key>
GROQ_MODEL=<supported-model-id>
```

## Repository map

```text
backend/
  app/api/          Authentication, repositories, chat, graph and evaluation routes
  app/services/     Parsing, retrieval, generation, evaluation and snapshot restoration
  app/models/       Relational data models
  app/onnx_minilm.py
  tests/            Regression tests, capacity probes and live smoke scripts
  Dockerfile.cloud  CPU-only deployment image
frontend/
  src/pages/        Dashboard and workspace views
  src/components/   Chat, source viewer, graph and settings controls
  src/services/     API client, streamed responses and consent handling
docs/images/        Screenshots used above
docker-compose.yml   Local services and persistent volume
render.yaml          Cloud backend configuration
```

## Known limits

- Import graphs cover statically resolved repository imports. Runtime dispatch, dynamic imports and external systems can be missing.
- Retrieval depends on the indexed text and query. Open the cited lines when a conclusion matters; generated README drafts also need review.
- Render Free can sleep, and its worker disk is ephemeral. Supabase Free can pause after inactivity. Cold starts, shared quotas and remote provider availability affect response times. Sustained multi-user throughput has not been measured.
- The PWA can load its cached shell offline. Authentication, indexing and chat require a reachable backend.

## Maintainer and license

Maintained by **[Naman Singh (@Namansingh3264)](https://github.com/Namansingh3264)**. [Report an issue](https://github.com/Namansingh3264/RepoLenss/issues).

RepoLens is derived from **Code_Chat_AI**. The [MIT license](LICENSE) preserves the original copyright notice.
