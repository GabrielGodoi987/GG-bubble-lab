from unittest.mock import Mock, patch

import pytest
from langchain_core.messages import HumanMessage, SystemMessage

from system.retrieval.query_expansion.hipotetic_document import (
    QUERY_EXPANSION_SYSTEM_PROMPT,
    hipotetic_document_query_expansion,
)

MODULE = "system.retrieval.query_expansion.hipotetic_document"


def test_generates_document_with_dedicated_prompt():
    model = Mock()
    model.invoke.return_value.content = "  Banks create deposits when lending.  "
    embedding_model = Mock()
    embedding_model.embed_documents.return_value = [[0.1, 0.2, 0.3]]
    with (
        patch(f"{MODULE}.get_qwen_model", return_value=model),
        patch(f"{MODULE}.get_embedding_model", return_value=embedding_model),
    ):
        result = hipotetic_document_query_expansion(" How do banks create money? ")

    assert result == [0.1, 0.2, 0.3]
    embedding_model.embed_documents.assert_called_once_with(
        ["Banks create deposits when lending."]
    )
    messages = model.invoke.call_args.args[0]
    assert isinstance(messages[0], SystemMessage)
    assert messages[0].content == QUERY_EXPANSION_SYSTEM_PROMPT
    assert isinstance(messages[1], HumanMessage)
    assert messages[1].content == "How do banks create money?"


def test_empty_question_does_not_call_model():
    with patch(f"{MODULE}.get_qwen_model") as get_model:
        with pytest.raises(ValueError, match="question cannot be empty"):
            hipotetic_document_query_expansion(" \n ")
    get_model.assert_not_called()


@pytest.mark.parametrize("content", ["", "  ", []])
def test_rejects_empty_or_unsupported_response(content):
    model = Mock()
    model.invoke.return_value.content = content
    with patch(f"{MODULE}.get_qwen_model", return_value=model):
        with pytest.raises(RuntimeError) as error:
            hipotetic_document_query_expansion("How do banks create money?")
    assert isinstance(error.value.__cause__, ValueError)


def test_model_failure_preserves_original_cause():
    model = Mock()
    failure = ConnectionError("Ollama unavailable")
    model.invoke.side_effect = failure
    with patch(f"{MODULE}.get_qwen_model", return_value=model):
        with pytest.raises(RuntimeError, match="Failed to generate") as error:
            hipotetic_document_query_expansion("How do banks create money?")
    assert error.value.__cause__ is failure


def test_embedding_failure_preserves_original_cause():
    model = Mock()
    model.invoke.return_value.content = "Banks create deposits when lending."
    embedding_model = Mock()
    failure = ConnectionError("Embedding model unavailable")
    embedding_model.embed_documents.side_effect = failure
    with (
        patch(f"{MODULE}.get_qwen_model", return_value=model),
        patch(f"{MODULE}.get_embedding_model", return_value=embedding_model),
    ):
        with pytest.raises(RuntimeError, match="Failed to embed") as error:
            hipotetic_document_query_expansion("How do banks create money?")
    assert error.value.__cause__ is failure


@pytest.mark.parametrize("embeddings", [[], [[]], [[0.1], [0.2]]])
def test_rejects_empty_or_unexpected_embeddings(embeddings):
    model = Mock()
    model.invoke.return_value.content = "Banks create deposits when lending."
    embedding_model = Mock()
    embedding_model.embed_documents.return_value = embeddings
    with (
        patch(f"{MODULE}.get_qwen_model", return_value=model),
        patch(f"{MODULE}.get_embedding_model", return_value=embedding_model),
    ):
        with pytest.raises(RuntimeError, match="Failed to embed") as error:
            hipotetic_document_query_expansion("How do banks create money?")
    assert isinstance(error.value.__cause__, ValueError)
