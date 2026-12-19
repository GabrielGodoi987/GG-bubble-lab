from unittest.mock import Mock, patch

import pytest
import chromadb
from langchain_core.documents import Document

from system.ingestion.data_ingestion_pipeline import (
    document_chunking, embbed_chunks, get_documents_content,
)
from system.ingestion.chroma_storage import document_is_stored, document_key, store_embeddings
from system.ingestion import main as ingestion_main


def test_content_cleaning_removes_repeated_boundaries_and_preserves_metadata():
    documents = [
        Document(
            page_content=f"Manual\n  Content   {index}  \nConfidential\n{index + 1}",
            metadata={"source": "manual.pdf", "page": index},
        )
        for index in range(3)
    ]
    # A footer above a page number is not a boundary line; preserve it.
    result = get_documents_content(documents)
    assert [doc.page_content for doc in result] == [
        f"Content {index}\nConfidential" for index in range(3)
    ]
    assert result[0].metadata == documents[0].metadata
    assert documents[0].page_content.startswith("Manual\n")


def test_content_cleaning_skips_blank_pages_and_keeps_other_sources():
    documents = [
        Document(page_content=text, metadata={"source": "a.pdf"})
        for text in ("Footer\nBody one\nRepeated", "Footer\nBody two\nRepeated", "Footer\nBody three\nRepeated")
    ]
    documents.extend([
        Document(page_content=" \n\t"),
        Document(page_content="Page 4"),
        Document(page_content="Repeated", metadata={"source": "b.pdf"}),
    ])
    assert [doc.page_content for doc in get_documents_content(documents)] == [
        "Body one", "Body two", "Body three", "Repeated",
    ]


def test_embeddings_are_batched_and_keep_documents_in_order():
    chunks = [Document(page_content=str(i), metadata={"index": i}) for i in range(5)]
    model = Mock()
    model.embed_documents.side_effect = [[[0.0], [1.0]], [[2.0], [3.0]], [[4.0]]]
    progress = Mock()

    with patch("system.ingestion.data_ingestion_pipeline.get_embedding_model", return_value=model):
        result = embbed_chunks(chunks, batch_size=2, on_progress=progress)

    assert result == list(zip(chunks, [[0.0], [1.0], [2.0], [3.0], [4.0]]))
    assert model.embed_documents.call_count == 3
    assert progress.call_args_list[-1].args == (5, 5)


def test_identical_text_on_different_pages_has_distinct_keys():
    first = Document(page_content="Repeated text", metadata={"source": "a.pdf", "page": 0})
    second = Document(page_content="Repeated text", metadata={"source": "a.pdf", "page": 1})
    assert document_key(first) != document_key(second)
    assert document_key(first) == document_key(first)


def test_embeddings_reject_incomplete_model_response():
    model = Mock()
    model.embed_documents.return_value = []
    with patch("system.ingestion.data_ingestion_pipeline.get_embedding_model", return_value=model):
        with pytest.raises(ValueError, match="unexpected number"):
            embbed_chunks([Document(page_content="text")])


def test_chroma_idempotence_and_incomplete_write():
    collection = chromadb.EphemeralClient().create_collection("ingestion_test")
    document = Document(page_content="a" * 1501, metadata={"source": "example"})
    key = document_key(document)
    chunks = document_chunking([document])
    embeddings = [(chunk, [float(index), 1.0]) for index, chunk in enumerate(chunks)]

    store_embeddings(collection, key, embeddings[:1])
    assert not document_is_stored(collection, key, len(chunks))
    store_embeddings(collection, key, embeddings)
    assert document_is_stored(collection, key, len(chunks))
    store_embeddings(collection, key, embeddings)
    assert collection.count() == len(chunks)
    stored = collection.get(ids=[f"{key}:1"], include=["metadatas"])
    assert stored["metadatas"][0]["chunk_index"] == 1
    assert collection.get(include=["metadatas"])["metadatas"][0]["document_key"] == key
    assert document_key(Document(page_content="changed", metadata=document.metadata)) != key


def test_main_skips_stored_documents_and_stores_new_ones():
    existing = Document(page_content="existing")
    new = Document(page_content="new")
    collection = Mock()
    with (
        patch.object(ingestion_main, "load_documents", return_value=[existing, new]),
        patch.object(ingestion_main, "get_collection", return_value=collection),
        patch.object(ingestion_main, "document_is_stored", side_effect=[True, False]),
        patch.object(ingestion_main, "embbed_chunks", return_value=[(new, [1.0])]) as embed,
        patch.object(ingestion_main, "store_embeddings") as store,
    ):
        ingestion_main.main()

    embed.assert_called_once()
    assert embed.call_args.args[0][0].page_content == "new"
    store.assert_called_once_with(collection, document_key(new), [(new, [1.0])])
