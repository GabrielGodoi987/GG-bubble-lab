import pytest

from system.evals.retrieval import evaluate, score_case


def test_metrics_count_multiple_relevant_documents():
    assert score_case(["a", "b"], ["x", "b", "a"], 2) == {
        "hit": 1.0, "recall": 0.5, "reciprocal_rank": 0.5
    }
    with pytest.raises(ValueError):
        score_case([], ["a"], 1)


def test_evaluation_uses_vector_ranking_and_excludes_unlabeled_cases():
    class Model:
        def embed_documents(self, texts):
            return [[1.0, 0.0] if text in ("first", "question") else [0.0, 1.0] for text in texts]

    corpus = [{"id": "a", "text": "first"}, {"id": "b", "text": "second"}]
    cases = [
        {"id": "one", "category": "test", "question": "question", "relevant_document_ids": ["a"]},
        {"id": "empty", "category": "test", "question": "unknown", "relevant_document_ids": []},
    ]
    report = evaluate(corpus, cases, Model(), [1, 3])
    assert report["cases"][0]["retrieved_ids"][0] == "a"
    assert report["summary"]["1"] == {"hit": 1.0, "recall": 1.0, "reciprocal_rank": 1.0}
    assert report["excluded_without_relevant_documents"] == ["empty"]
