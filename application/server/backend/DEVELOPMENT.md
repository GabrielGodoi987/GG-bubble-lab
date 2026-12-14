# Development

## Structure

```text
GG-bubble-lab/
├── .git/
├── docker-compose.yaml
├── application/
│   └── server/
│       └── backend/
│           ├── api/             # FastAPI app and routes
│           ├── core/            # Configuration and shared clients
│           ├── system/
│           │   ├── ingestion/   # Document loading, embeddings, and storage
│           │   ├── retrieval/   # Vector search over ingested chunks
│           │   └── evals/       # Datasets, fixtures, and rubrics
│           └── tests/
└── frontend/                    # React, TypeScript, Vite, Tailwind, and shadcn
    └── src/
        ├── api/                 # HTTP calls to the backend
        ├── components/
        │   ├── ui/              # Editable shadcn components
        │   └── chat/            # Bubble Lab custom components
        └── data/                # Demo conversations
```

## Run locally

Requirements: Python 3.10+, Node.js 22.12+ (or 24 LTS), Docker, and Docker Compose. The local environment was validated with Python 3.14 and Node 24.

After installing backend and frontend dependencies as described below, start both development servers from the repository root with `python3 dev.py`. Press Ctrl+C to stop both. Start Chroma and Redis separately with `docker compose up -d --wait`, and ensure Ollama is running with the configured models. The launcher does not start or stop those services.

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r application/server/backend/requirements-dev.txt
python -m playwright install chromium  # browser used by PlaywrightURLLoader
cp application/server/backend/.env.example application/server/backend/.env
docker compose up -d --wait
cd application/server/backend
python -m uvicorn api.main:app --reload
```

In another terminal, from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

- UI: http://localhost:5173
- Swagger: http://localhost:8000/docs
- API health: http://localhost:8000/api/v1/health
- ChromaDB: http://localhost:8000/api/v1/health/chroma
- Redis: http://localhost:8000/api/v1/health/redis
- Chat: `POST http://localhost:8000/api/v1/chat`

The legacy `/api/health`, `/api/health/chroma`, and `/api/health/redis` endpoints remain available for compatibility with the first frontend version. The API starts without the databases; database routes return 503 when they cannot connect. The frontend uses the Vite proxy, so no extra CORS setup is needed in development. The chat endpoint retrieves corpus passages and sends them to the configured Qwen model on Ollama. It requires Chroma, the configured embedding model, and Qwen; it does not retain conversation history. Conversations live in browser memory and reset on reload.

## Document ingestion

With Chroma running and Ollama serving `bge-m3:latest`, run from the backend directory:

```bash
python -m system.ingestion.main
```

The pipeline loads the configured topics, generates embeddings, and stores them in Chroma. Previously stored documents are skipped after loading.

## Search ingested documents

With Chroma and the configured Ollama embedding model running, execute from the backend directory:

```bash
python -m system.retrieval.main
```

Enter a question to see up to five chunks, their sources and cosine similarity scores. The existing collection uses L2 indexing, so the search scans its stored vectors and calculates cosine similarity exactly; this becomes slower as the collection grows. Use the same embedding model used for ingestion.

## Test grounded answers

With Chroma and the configured Ollama embedding and Qwen models running, execute from the backend directory:

```bash
python -m system.generation.main
```

Enter a question to generate an answer using retrieved corpus passages. The answer includes the retrieved sources. The command does not retain conversation history.

## Shared ChromaDB client

All fields in `core/config.py` can be overridden through uppercase environment variables or the backend `.env` file. Defaults support local development; see `.env.example` for every available setting. Restart the backend after changes because settings and model clients are cached. `QWEN_MODEL` accepts any chat model available on the configured Ollama server. Hosted OpenAI models are not supported by the current Ollama-only clients and require a provider integration. Changing the embedding model requires reindexing documents; changing only the chat model does not.

In any module executed inside the backend:

```python
from core.clients import get_chroma_client

client = get_chroma_client()
client.heartbeat()
```

The first call opens the connection; subsequent calls reuse the same client per process, including under concurrent access. If the first connection fails, the next attempt can try again. Settings are read from `application/server/backend/.env` or environment variables; restart the process after changing them. No collection is created automatically. The future LangChain integration can receive this client in the `client` argument of `langchain_chroma.Chroma`, along with the embedding model you choose.

Compose exposes Chroma on `127.0.0.1:8001` and Redis on `127.0.0.1:6379`. The `chroma_data` and `redis_data` volumes persist data. Redis uses AOF. `docker compose down` preserves the volumes; `docker compose down -v` deletes their data. Redis is available for future experiments; it does not store sessions yet.

## Checks

With the virtual environment active, in `application/server/backend/`:

```bash
python -m pytest -q
```

In `frontend/`:

```bash
npm run build
npm run lint
```

The fixtures are synthetic; review answers with the human rubric in `system/evals/rubrics/`.

## UI and future deployment

The official shadcn components are in `frontend/src/components/ui/` and can be edited. The custom theme is in `frontend/src/index.css`. New components can be added with `npx shadcn@latest add component-name` inside `frontend/`.

Git lives only at the repository root. The frontend generates `frontend/dist/` with `npm run build`. To host the application in the future, serve that directory and configure an `/api` proxy to the FastAPI process. The current Compose setup manages only ChromaDB and Redis; it is not a complete deployment configuration.
