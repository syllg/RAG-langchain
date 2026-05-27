# RAG Chatbot with LangChain

A full-stack RAG (Retrieval-Augmented Generation) pipeline built with **FastAPI** (backend) and **Next.js** (frontend). Features include document upload, LangChain-based parsing, chunking, embedding, Qdrant vector indexing, MongoDB metadata & chat history storage, user/workspace-filtered retrieval, LLM-generated answers with citations, and monitoring dashboards.

## Features

- Upload PDF, DOCX, TXT, Markdown, CSV, and HTML files.
- File validation: type, size, empty file, and SHA-256 duplicate detection.
- LangChain `RecursiveCharacterTextSplitter` for intelligent chunking.
- Configurable embeddings via `.env`.
- Qdrant vector store with metadata filtering by `user_id`, `workspace_id`, and `document_id`.
- MongoDB collections for `documents`, `chunks`, `chat_sessions`, `chat_messages`, and `retrieval_logs`.
- Multi-turn chat with history-aware query rewriting.
- Citation / source attribution from retrieved chunks.
- Monitoring endpoints for health, ingestion status, retrieval logs, chat quality, and vector store statistics.
- Next.js 16 frontend with shadcn/ui and Tailwind CSS.

## Architecture

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   Next.js   │──────▶   FastAPI   │──────▶   Qdrant    │
│  (Port 3000)│◀─────│  (Port 8000)│◀─────│ (Port 6333) │
└─────────────┘      └──────┬──────┘      └─────────────┘
                            │
                            ▼
                     ┌─────────────┐
                     │   MongoDB   │
                     │ (Port 27017)│
                     └─────────────┘
```

## Setup

### 1. Environment

Copy the environment template:

```bash
cp .env.example .env
```

Fill in `OPENAI_API_KEY` inside `.env`.

### 2. Run with Docker Compose (Recommended)

Start all services (API, Frontend, MongoDB, Qdrant) at once:

```bash
docker compose up --build -d
```

Or use the Makefile:

```bash
make docker-build
```

Access the application:
- **Frontend UI**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs (Swagger UI)**: http://localhost:8000/docs

### 3. Run Frontend Locally (Development)

For faster hot-reload during frontend development:

```bash
cd frontend
npm install
npm run dev
```

Or from the project root:

```bash
make install-frontend
make frontend
```

Open your browser at **http://localhost:3000**

### 4. Run Backend Locally (without Docker)

Make sure MongoDB and Qdrant are running, then update `.env`:

```env
MONGODB_URI=mongodb://localhost:27017
QDRANT_URL=http://localhost:6333
```

Then run:

```bash
make dev
```

## Frontend Pages

- **Dashboard** - System statistics & health overview
- **Documents** - File upload & document list
- **Chunk Preview** - Visualize chunk splitting with adjustable chunk size / overlap sliders
- **Chat** - RAG Q&A testing interface

## Makefile Commands

```bash
make help              # Show all available commands
make docker-build      # Build & start all services (API + Frontend + DBs)
make docker-up         # Start all services
make docker-down       # Stop all services
make docker-logs       # Follow API container logs
make docker-logs-all   # Follow logs from all containers
make docker-clean      # Stop and remove all containers, networks, and volumes
make frontend          # Start Next.js frontend dev server
make dev               # Start FastAPI with auto-reload
make api               # Start FastAPI in production mode
make test              # Run all tests
make test-coverage     # Run tests with coverage report
make lint              # Run ruff linter
make format            # Run ruff formatter
make chunk-preview     # Preview chunk splitting via CLI
make upload-test       # Upload sample PDF for testing
make chat-test         # Send a test chat message
make health            # Check API health endpoint
make env-check         # Verify .env configuration
```

## Main API Endpoints

- `POST /documents/upload`
- `GET /documents`
- `GET /documents/{document_id}`
- `DELETE /documents/{document_id}`
- `POST /documents/{document_id}/reindex`
- `GET /documents/{document_id}/chunks`
- `POST /chat`
- `POST /chat/sessions`
- `GET /chat/sessions`
- `GET /chat/sessions/{session_id}`
- `DELETE /chat/sessions/{session_id}`
- `GET /monitoring/health`
- `GET /monitoring/ingestion-status`
- `GET /monitoring/retrieval-logs`
- `GET /monitoring/chat-quality`
- `POST /chunk-preview` - Preview chunk splitting without indexing

## Example: Upload Document

```bash
curl -X POST http://localhost:8000/documents/upload \
  -F "file=@docs/company_policy.pdf" \
  -F "user_id=user_001" \
  -F "workspace_id=workspace_001"
```

## Example: Chat Query

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_001",
    "workspace_id": "workspace_001",
    "query": "What is the refund policy?"
  }'
```

## RAG Quality Debugging

Use `GET /monitoring/chat-quality` as a checklist. Recommended debug order:

1. Ensure documents have status `indexed`.
2. Check document parsing results.
3. Review chunk size, overlap, and metadata (page / source).
4. Confirm the embedding model is identical for indexing and querying.
5. Check `GET /monitoring/retrieval-logs` for top-k relevance.
6. Adjust `RETRIEVAL_TOP_K` or `RETRIEVAL_SCORE_THRESHOLD` if needed.
7. Ensure the system prompt forces answers to be based on the provided context.

## Testing

```bash
pytest
# or
make test
```

## Project Structure

```
.
├── app/                    # Backend FastAPI
│   ├── api/                # API routers
│   ├── core/               # Config & settings
│   ├── services/           # Business logic (RAG pipeline)
│   └── main.py             # Application entry point
├── frontend/               # Next.js + shadcn/ui
│   ├── src/app/            # App router pages
│   ├── src/components/     # React components
│   └── Dockerfile          # Frontend container image
├── tests/                  # Pytest test suite
├── data/uploads/           # Uploaded files (gitignored)
├── docker-compose.yml      # All services orchestration
├── Dockerfile              # Backend container image
├── Makefile                # Development commands
├── requirements.txt        # Python dependencies
└── .env.example            # Environment variables template
```

## Notes Before Pushing to Repository

The following files are **excluded** from Git (already listed in `.gitignore`):
- `.env` and all environment files
- `__pycache__/` and `*.pyc`
- `node_modules/`
- `.venv/` or `venv/`
- Uploaded files (`data/uploads/*`)
- Local IDE configs (`.vscode/`, `.idea/`)
- `.agents/` and `skills-lock.json`
- Private / privacy-related documents

Always verify before committing:

```bash
git status
```
