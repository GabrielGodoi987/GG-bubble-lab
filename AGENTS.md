# Repository Guidelines

## Project Structure & Module Organization

- `application/server/backend/api/` contains FastAPI routes; `core/` holds settings and shared clients.
- `application/server/backend/system/ingestion/` loads and chunks documents, generates embeddings, and stores them in Chroma. `system/retrieval/` searches the collection; `system/evals/` contains datasets and evaluation scripts.
- Backend tests live in `application/server/backend/tests/`. The React and TypeScript frontend is in `frontend/src/`, with UI components in `components/` and static assets in `frontend/public/`.
- `docker-compose.yaml` starts Chroma and Redis. See `application/server/backend/DEVELOPMENT.md` for setup details.

## Build, Test, and Development Commands

From the repository root, create a Python virtual environment and install dependencies with `python -m pip install -r application/server/backend/requirements-dev.txt`. Start services with `docker compose up -d --wait`.

From `application/server/backend/`:

- `python -m uvicorn api.main:app --reload` starts the API.
- `python -m pytest -q` runs backend tests.
- `python -m system.ingestion.main` ingests documents; `python -m system.retrieval.main` opens the search CLI. Both require configured services; ingestion also needs the Ollama embedding model.
- `python -m system.evals.retrieval` evaluates retrieval on the synthetic corpus using Ollama.

From `frontend/`, run `npm ci`, then `npm run dev` for Vite, `npm run build` for TypeScript checking and production assets, or `npm run lint` for Oxlint.

## Coding Style & Naming Conventions

Write code, comments, documentation, and user-facing messages in English. Follow existing style: four spaces and `snake_case` for Python; two spaces, TypeScript, and descriptive React component names for frontend code. Keep modules focused and add type annotations where they clarify interfaces. Follow existing file naming, such as `test_ingestion.py` and `chat-message.tsx`.

## Testing Guidelines

Use pytest for backend tests; name files `test_*.py` and functions `test_*`. Test behavior and failure cases, using mocks or isolated Chroma collections when appropriate. Run relevant tests before submitting changes; no coverage threshold is currently configured. Evaluation datasets are synthetic and do not establish production retrieval quality.

## Commit & Pull Request Guidelines

Recent commits use concise Conventional Commit-style subjects, such as `feat: add document ingestion and retrieval evaluation`. Describe the behavior changed and validation performed in pull requests; link relevant issues and include screenshots for visible UI changes when useful.

## Configuration

Copy `application/server/backend/.env.example` to `.env` for local settings. Keep secrets and generated evaluation reports out of commits. Model names and service endpoints are configurable through environment variables.
