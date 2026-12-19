![Bubble Lab — RAG evaluation with economic bubbles](assets/bubble-lab-banner.png)

# Bubble Lab

Bubble Lab is a local RAG playground for learning about economic bubbles and testing how well a model answers from retrieved evidence. It separates two questions: **did retrieval find useful passages, and did the answer stay within what those passages support?**

## How it works

```text
Local PDFs → page loading and cleaning → chunks → BGE-M3 embeddings → ChromaDB
Question → hypothetical passage → retrieve up to 20 passages → rerank up to 5
Selected passages → Qwen → streamed answer + sources
```

- **Backend:** Python, FastAPI, LangChain, ChromaDB and Ollama.
- **Frontend:** React, TypeScript and Vite.
- **Local services:** Docker Compose runs ChromaDB and Redis. Redis does not store chat sessions.
- **Evaluation:** A labeled synthetic dataset for retrieval, plus fixtures and a human-review rubric for answers.

### Query expansion with a hypothetical document

The query expansion helper in `system/retrieval/query_expansion/hipotetic_document.py`
uses Qwen to turn a question into a hypothetical document passage and returns
the generated text as a `str`. The answer pipeline passes this expanded text to
the vector store, which embeds it with the same BGE-M3 model used for the indexed
documents. Generation failures raise descriptive exceptions while preserving
the original cause.

The dedicated system prompt requests one English paragraph of approximately
100–160 words, using the academic vocabulary of the economics and finance corpus.
It preserves the question's intent and discourages invented statistics and
citations. Reference excerpts, when included in the model input, can guide the
wording; the current helper supplies only the question and the domain prompt.

The expanded retrieval flow is:

```text
Question → Qwen hypothetical passage → BGE-M3 query vector → ChromaDB candidates
Original question + candidates → cross-encoder reranking → evidence-based answer
```

**Integration status:** expansion is connected to the answer pipeline. Retrieval
uses the generated passage and a default relevance threshold of 0.6; reranking
compares the original question with the retrieved candidates and selects up to
5 passages for the final answer. The hypothetical passage is a search aid;
answers and citations must use the actual retrieved documents. Its effect on
retrieval quality has not yet been evaluated.

### Streaming responses

The frontend consumes `POST /api/v1/chat/stream` as newline-delimited JSON events.
Generated tokens appear progressively with a typing cursor; the final event
includes the complete answer and sources. A failure preserves the partial answer
and displays an error. The interface respects reduced-motion preferences, and
the existing non-streaming chat endpoint remains available.

## Run locally

**Prerequisites:** Python 3.10+, Node.js 22.12+ (or Node 24 LTS), Docker with Compose, and Ollama. Run the commands from the repository root unless noted.

### 1. Set up the backend

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r application/server/backend/requirements-dev.txt
python -m playwright install chromium
cp -n application/server/backend/.env.example application/server/backend/.env
```

The virtual environment holds the Python dependencies. Playwright's Chromium is used by the web-page loader. The last command copies the local configuration template without overwriting an existing `.env`.

### 2. Start ChromaDB and Redis

```bash
docker compose up -d --wait
docker compose ps
```

| Service | Host address | Purpose |
| --- | --- | --- |
| ChromaDB | `http://127.0.0.1:8001` | Stores document chunks and vectors. Port `8001` on the host maps to `8000` inside the container. |
| Redis | `127.0.0.1:6379` | Local Redis service; not used for chat persistence. |

ChromaDB uses the `chroma_data` Docker volume, so stopping the containers does not remove the index. FastAPI uses host port `8000`, separate from ChromaDB's host port.

### 3. Start Ollama and download the models

With Ollama running locally at `http://127.0.0.1:11434`:

```bash
ollama pull bge-m3:latest
ollama pull qwen2.5:1.5b
```

**BGE-M3** embeds documents, questions, and hypothetical passages for retrieval.
**Qwen** generates hypothetical passages and answers from the retrieved evidence.
These are the defaults in `.env.example`. Reranking uses
`cross-encoder/ms-marco-MiniLM-L-6-v2` through `sentence-transformers`; its weights
are downloaded on first use and then cached locally.

### 4. Ingest and index documents

With the virtual environment active and ChromaDB and Ollama running:

```bash
(cd application/server/backend && python -m system.ingestion.main)
```

Place PDF files in `rag-files/` at the repository root, including subdirectories.
This directory is ignored by Git. The ingestion pipeline loads each PDF by page,
normalizes whitespace, removes empty text pages and selected recurring boundary
lines, and creates chunks of 500 characters with an overlap of 250. Boundary
cleaning is heuristic; image-only pages require OCR before ingestion.

The pipeline stores chunks, embeddings, source paths, zero-based page numbers,
and chunk indices in ChromaDB. IDs use `<document_key>:<chunk_index>`, with the
key derived from the source, page, cleaned text, embedding model, and chunking
version. Identical reruns skip complete pages; changed pages create new keys and
do not automatically remove old records. Run ingestion before searching a fresh
index.

### 5. Start the web app

```bash
(cd frontend && npm ci)
python3 dev.py
```

`npm ci` installs the locked frontend dependencies. `dev.py` starts FastAPI and Vite together; it does not start Docker or Ollama.

- Chat UI: [localhost:5173](http://localhost:5173)
- FastAPI / Swagger: [localhost:8000/docs](http://localhost:8000/docs)
- ChromaDB connection check: [localhost:8000/api/v1/health/chroma](http://localhost:8000/api/v1/health/chroma)

See [Development](application/server/backend/DEVELOPMENT.md) for settings, health checks and separate server commands.

## Inspect retrieval and answers

With the virtual environment active, run these from `application/server/backend/`:

| Goal | Command |
| --- | --- |
| Inspect retrieved passages, source URLs and scores | `python -m system.retrieval.main` |
| Generate an answer with retrieved context in the terminal | `python -m system.generation.main` |
| Run the synthetic retrieval evaluation | `python -m system.evals.retrieval --output system/evals/results/retrieval.json` |
| Run backend tests | `python -m pytest -q` |

The retrieval evaluation reports Hit@k, Recall@k and MRR@k on a synthetic dataset. These metrics do not measure answer quality or establish performance on the Wikipedia corpus. See the [evaluation notes](application/server/backend/system/evals/README.md).

## References

- [LangChain Python documentation](https://docs.langchain.com/oss/python/langchain/overview): document loading and RAG integrations.
- [Chroma documentation](https://docs.trychroma.com/docs/overview/introduction): vector storage and retrieval.
- [Ollama documentation](https://docs.ollama.com/): running embedding and chat models locally.
- [TIC em Trilhas](https://ticemtrilhas.org.br/) and [vnt/school](https://www.venturus.org.br/venturus/vnt-school): learning resources that informed this project.
