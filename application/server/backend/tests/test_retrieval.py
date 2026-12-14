from unittest.mock import patch
from uuid import uuid4

import chromadb
import pytest
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

from system.retrieval.retriever.retriever import vector_search


class FixedEmbeddings(Embeddings):
    def embed_documents(self, texts):
        return [[1.0, 0.0] for _ in texts]

    def embed_query(self, text):
        return [1.0, 0.0]


def test_threshold_filters_documents_with_real_chroma(capsys):
    client = chromadb.EphemeralClient()
    collection = client.create_collection(f"test_{uuid4().hex}")
    collection.add(ids=["near", "far"], documents=["Relevant", "Unrelated"],
                   embeddings=[[1.0, 0.0], [0.0, 1.0]])
    store = Chroma(client=client, collection_name=collection.name,
                   embedding_function=FixedEmbeddings())
    try:
        with patch("system.retrieval.retriever.retriever.get_vectorstore", return_value=store):
            results = vector_search("question", score_threshold=0.70)
            assert [item.page_content for item in results] == ["Relevant"]
            assert results[0].metadata["relevance_score"] == pytest.approx(1.0)
            assert results[0].metadata["score_threshold"] == 0.70
            output = capsys.readouterr().out
            assert "ID: near" in output
            assert "ID: far" not in output
            assert "Threshold: 0.700000" in output
            collection.delete(ids=["near"])
            assert vector_search("question") == []
    finally:
        client.delete_collection(collection.name)


@pytest.mark.parametrize("question,limit,threshold", [(" ", 3, .7), ("q", 0, .7), ("q", 3, 1.1)])
def test_invalid_search_input(question, limit, threshold):
    with pytest.raises(ValueError):
        vector_search(question, limit, score_threshold=threshold)
