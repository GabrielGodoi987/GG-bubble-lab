![Bubble Lab — RAG evaluation with economic bubbles](assets/bubble-lab-banner.png)

# Bubble Lab

Bubble Lab is a local RAG playground for learning about economic bubbles and testing how well a model answers from retrieved evidence. It separates two questions: **did retrieval find useful passages, and did the answer stay within what those passages support?**

## How it works

```text
Configured sources → LangChain ingestion → BGE-M3 embeddings → ChromaDB
Question → retrieve passages → Qwen via Ollama → answer + retrieved sources
```

- **Backend:** Python, FastAPI, LangChain, ChromaDB and Ollama.
- **Frontend:** React, TypeScript and Vite.
- **Local services:** Docker Compose runs ChromaDB and Redis. Redis does not store chat sessions.
- **Evaluation:** A labeled synthetic dataset for retrieval, plus fixtures and a human-review rubric for answers.

## Explore the implementation: `feat/hipotetic_search`

This development branch extends the project with PDF ingestion, semantic query
expansion through a hypothetical document, and cross-encoder reranking. The goal
is to investigate whether a question expressed in the corpus's vocabulary can
retrieve more useful evidence before the final answer is generated.

Use the links below to review the actual implementation directly from this README:

| Component | What it does | Read the code |
| --- | --- | --- |
| Hypothetical document expansion | Uses a dedicated Qwen prompt to generate an economics passage, embeds it with BGE-M3, and returns a vector. Validates responses and preserves the causes of model failures. | [Prompt and expansion function](https://github.com/GabrielGodoi987/GG-bubble-lab/blob/feat/hipotetic_search/application/server/backend/system/retrieval/query_expansion/hipotetic_document.py) |
| Candidate reranking | Scores question–passage pairs with `cross-encoder/ms-marco-MiniLM-L-6-v2`, sorts by relevance, and returns the highest-scoring documents. Model loading is deferred until needed. | [Reranker](https://github.com/GabrielGodoi987/GG-bubble-lab/blob/feat/hipotetic_search/application/server/backend/system/retrieval/retriever/re_ranker.py) |
| Answer pipeline | Retrieves up to 20 candidates and reranks up to 8 before constructing the evidence passed to Qwen. | [Answer composition](https://github.com/GabrielGodoi987/GG-bubble-lab/blob/feat/hipotetic_search/application/server/backend/system/retrieval/answer.py) |
| PDF processing | Loads individual pages, cleans text, removes selected recurring boundary lines, and creates overlapping chunks while preserving source metadata. | [Ingestion pipeline](https://github.com/GabrielGodoi987/GG-bubble-lab/blob/feat/hipotetic_search/application/server/backend/system/ingestion/data_ingestion_pipeline.py) |
| Storage and traceability | Builds deterministic IDs from source, page, content, model, and chunking version. Stores chunk indices and supports retrying incomplete writes. | [ChromaDB storage](https://github.com/GabrielGodoi987/GG-bubble-lab/blob/feat/hipotetic_search/application/server/backend/system/ingestion/chroma_storage.py) |
| Verification | Checks prompt construction, embedding output, failure handling, reranking order, and empty candidate handling with simulated models. | [Expansion tests](https://github.com/GabrielGodoi987/GG-bubble-lab/blob/feat/hipotetic_search/application/server/backend/tests/test_query_expansion.py) · [Reranking tests](https://github.com/GabrielGodoi987/GG-bubble-lab/blob/feat/hipotetic_search/application/server/backend/tests/test_reranker.py) |

**Published branch status:** the expansion helper generates a query vector, but
connecting that vector to the answer pipeline is still pending. The published
pipeline searches with the original question before reranking. Retrieval quality
improvements are an experiment to evaluate, not an established result.
[Browse the full branch](https://github.com/GabrielGodoi987/GG-bubble-lab/tree/feat/hipotetic_search).

## Engineering approach and development status

The project makes retrieval and answer generation separately inspectable:
retrieval exposes relevance scores and thresholds, while answers cite the
retrieved passages and explicitly acknowledge missing evidence. Synthetic
evaluation results are kept separate from claims about real-world quality.

The `main` branch currently ingests Wikipedia documents and searches using the
original question. Work on PDF ingestion, reranking, and hypothetical-document
query expansion is available in
[`feat/hipotetic_search`](https://github.com/GabrielGodoi987/GG-bubble-lab/tree/feat/hipotetic_search).
The sections below describe that branch's implementation and remaining work.

### Query expansion with a hypothetical document

The expansion helper asks Qwen to write a hypothetical document passage about
the question, then embeds the generated text with the same BGE-M3 model used for
the indexed corpus. The intended benefit is to express a short question in the
terminology and explanatory style of the documents being searched.

The dedicated system prompt requests one English paragraph of approximately
100–160 words, using academic economics and finance vocabulary while preserving
the question's meaning. It discourages invented statistics, citations, and
empirical findings. The current helper provides the question and domain prompt;
it does not read the corpus to reproduce its exact wording.

```text
Question → Qwen hypothetical passage → BGE-M3 query vector → ChromaDB candidates
Original question + candidates → cross-encoder reranking → evidence-based answer
```

**Implemented on the feature branch:** document generation, embedding output as
`list[float]`, validation of empty responses, and separate error handling for
generation and embedding, preserving the original exception. Tests use simulated
models to verify the flow and failure cases without requiring running services.

**Remaining integration:** connect the generated vector to retrieval. The feature
branch's answer pipeline still searches with the original question, retrieves up
to 20 candidates, and reranks up to 8 with
`cross-encoder/ms-marco-MiniLM-L-6-v2`. The effect of expansion and reranking on
retrieval quality has not yet been evaluated. The generated passage is a search
aid; answers and citations must rely on actual retrieved documents.

### PDF ingestion and traceability

The feature branch loads local PDFs by page, cleans whitespace and selected
recurring boundary lines, and skips pages without extracted text. It preserves
source and page metadata when creating 500-character chunks with 250-character
overlap. Boundary cleaning is heuristic; image-only pages require OCR.

Chunk IDs follow `<document_key>:<chunk_index>`, with the key derived from the
source, page, cleaned content, embedding model, and chunking version. Complete
pages are skipped on identical reruns, and interrupted writes can be retried.
Changed content creates new keys; removing outdated records remains a separate
concern. The local `rag-files/` directory is excluded from Git on that branch.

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

**BGE-M3** embeds documents and questions for retrieval. **Qwen** generates answers from the retrieved passages. These are the defaults in `.env.example`.

### 4. Ingest and index documents

With the virtual environment active and ChromaDB and Ollama running:

```bash
(cd application/server/backend && python -m system.ingestion.main)
```

This runs the ingestion pipeline: it loads the configured sources, splits the documents into chunks, generates embeddings and stores the chunks and vectors in ChromaDB. Run it before asking the app to search a fresh index.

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
