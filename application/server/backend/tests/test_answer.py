import json
from unittest.mock import Mock, patch

import pytest
from langchain_core.documents import Document

from system.retrieval.answer import NO_CONTEXT_ANSWER, answer_question


def test_answer_uses_retrieved_passages_and_question():
    text = "A bubble can involve rising prices."
    result = [Document(page_content=text, metadata={"source": "https://example.org"})]
    model = Mock()
    model.invoke.return_value.content = "Prices may rise [1]."
    with patch("system.retrieval.answer.vector_search", return_value=result) as search, \
         patch("system.retrieval.answer.get_qwen_model", return_value=model):
        assert answer_question("What is a bubble?") == "Prices may rise [1].\n\nRetrieved sources:\n[1] https://example.org"
    search.assert_called_once_with("What is a bubble?", top_k=3)
    messages = model.invoke.call_args.args[0]
    payload = json.loads(messages[1].content)
    assert payload["question"] == "What is a bubble?"
    assert payload["passages"][0]["text"] == text
    assert payload["passages"][0]["source"] == "https://example.org"
    assert "only the provided corpus passages" in messages[0].content
    assert "Harvard economics professor" in messages[0].content
    prompt = " ".join(messages[0].content.split())
    assert "Respond in English" in prompt


def test_empty_context_does_not_call_language_model():
    with patch("system.retrieval.answer.vector_search", return_value=[]), \
         patch("system.retrieval.answer.get_qwen_model") as model:
        answer = answer_question("What is a bubble?")
        assert isinstance(answer, str)
        assert answer in NO_CONTEXT_ANSWER
        model.assert_not_called()
    with pytest.raises(ValueError):
        answer_question(" ")
