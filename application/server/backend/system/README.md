# RAG engine (reserved structure)

- `ingestion/`: future reading, cleaning, chunking, and indexing.
- `retrieval/`: future context search, reranking, and answer composition.
- `evals/`: datasets, rubrics, and evaluation exercise results.

No ingestion, retrieval, or answer generation is implemented at this stage.
The shared client lives in `core.clients.get_chroma_client`.
