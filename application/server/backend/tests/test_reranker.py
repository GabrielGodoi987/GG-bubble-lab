from unittest.mock import Mock, patch

from langchain_core.documents import Document

from system.retrieval.retriever.re_ranker import rerank


def test_reranking_scores_document_text_and_returns_highest_scores():
    documents = [Document(page_content=text) for text in ("First", "Second", "Third")]
    model = Mock()
    model.predict.return_value = [0.1, 0.9, 0.5]
    with patch("system.retrieval.retriever.re_ranker.get_reranker", return_value=model):
        result = rerank("Question?", documents, top_k=2)
    assert result == [(documents[1], 0.9), (documents[2], 0.5)]
    model.predict.assert_called_once_with([
        ["Question?", "First"], ["Question?", "Second"], ["Question?", "Third"],
    ])


def test_no_candidates_does_not_load_reranker():
    with patch("system.retrieval.retriever.re_ranker.get_reranker") as get_model:
        assert rerank("Question?", []) == []
    get_model.assert_not_called()
