"""Evaluate vector retrieval on the labeled synthetic corpus in an isolated Chroma."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import chromadb

from core.clients.embeddings import get_embedding_model
from core.config import get_settings

ROOT = Path(__file__).resolve().parent


def score_case(relevant_ids: list[str], retrieved_ids: list[str], k: int) -> dict:
    relevant = set(relevant_ids)
    if not relevant:
        raise ValueError("Retrieval metrics require at least one relevant document")
    ranked = retrieved_ids[:k]
    hits = relevant.intersection(ranked)
    first = next((i for i, doc_id in enumerate(ranked, 1) if doc_id in relevant), None)
    return {
        "hit": float(bool(hits)),
        "recall": len(hits) / len(relevant),
        "reciprocal_rank": 1 / first if first else 0.0,
    }


def evaluate(corpus: list[dict], cases: list[dict], model, k_values: list[int]) -> dict:
    ids = [item["id"] for item in corpus]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("Corpus must contain unique document IDs")
    eligible = [case for case in cases if case["relevant_document_ids"]]
    if not eligible:
        raise ValueError("No cases with labeled relevant documents")
    for case in eligible:
        unknown = set(case["relevant_document_ids"]) - set(ids)
        if unknown:
            raise ValueError(f"Unknown document IDs in {case['id']}: {sorted(unknown)}")

    collection = chromadb.EphemeralClient().create_collection(
        "retrieval_evaluation", metadata={"hnsw:space": "l2"}
    )
    collection.add(ids=ids, documents=[item["text"] for item in corpus],
                   embeddings=model.embed_documents([item["text"] for item in corpus]))
    query_vectors = model.embed_documents([case["question"] for case in eligible])
    if len(query_vectors) != len(eligible):
        raise ValueError("Unexpected number of query embeddings")
    results = collection.query(query_embeddings=query_vectors, n_results=min(max(k_values), len(ids)),
                               include=["distances"])
    details = []
    for index, case in enumerate(eligible):
        ranked = results["ids"][index]
        details.append({"id": case["id"], "category": case["category"],
                        "question": case["question"], "relevant_document_ids": case["relevant_document_ids"],
                        "retrieved_ids": ranked, "distances": results["distances"][index],
                        "metrics": {str(k): score_case(case["relevant_document_ids"], ranked, k) for k in k_values}})
    summary = {}
    for k in k_values:
        summary[str(k)] = {name: sum(item["metrics"][str(k)][name] for item in details) / len(details)
                           for name in ("hit", "recall", "reciprocal_rank")}
    return {"summary": summary, "cases": details,
            "excluded_without_relevant_documents": [case["id"] for case in cases if not case["relevant_document_ids"]]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    corpus = json.loads((ROOT / "datasets/corpus.json").read_text(encoding="utf-8"))
    cases = json.loads((ROOT / "datasets/cases.json").read_text(encoding="utf-8"))
    report = evaluate(corpus, cases, get_embedding_model(), [1, 3, 5])
    report.update({"embedding_model": get_settings().embedding_model,
                   "distance": "squared L2", "created_at": datetime.now(timezone.utc).isoformat()})
    output = json.dumps(report, ensure_ascii=False, indent=2)
    print(output)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
