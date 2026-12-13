# Retrieval evaluation

The labeled synthetic corpus and questions in `datasets/` provide a small, reproducible development benchmark. From the backend directory, with Ollama running and `bge-m3:latest` installed:

```bash
python -m system.evals.retrieval --output system/evals/results/retrieval.json
```

The runner embeds the corpus and questions using the configured embedding model, indexes them in a temporary in-memory Chroma collection using squared L2 distance (the ingestion collection's default), and reports results at k=1, 3, and 5. It does not modify the ingestion collection. The JSON report includes rankings, distances, per-case scores and aggregate scores.

- Hit@k: fraction of questions with at least one relevant document in the first k results.
- Recall@k: average fraction of labeled relevant documents recovered in the first k results.
- MRR@k: average reciprocal rank of the first relevant result, or zero when none appears in the first k.

Questions without labeled relevant passages are listed separately and excluded from these metrics. Nearest-neighbor search always returns results: those cases need a separately calibrated rejection threshold or answer-level assessment. Relevance labels are illustrative and incomplete; results on this small synthetic corpus do not establish quality on the Wikipedia collection or measure answer quality. The existing fixtures and rubric support separate answer evaluation. Reports in `results/` are local and ignored by Git.
