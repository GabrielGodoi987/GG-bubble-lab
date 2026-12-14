# RAG engine

- `ingestion/`: Wikipedia topic list and document loading; chunking and indexing are not implemented yet.
- `retrieval/`: future context search, reranking, and answer composition.
- `evals/`: datasets, rubrics, and evaluation exercise results.

The API exposes `POST /api/v1/chat`, which currently returns a placeholder answer until RAG is connected. The shared Chroma client lives in `core.clients.get_chroma_client`.
