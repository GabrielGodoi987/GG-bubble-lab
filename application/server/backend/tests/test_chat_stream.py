import asyncio
import json
from threading import Event
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import app
from api.routes.chat import ChatRequest, stream_chat


def test_stream_sends_tokens_and_complete_answer_with_sources():
    def answer(question, *, on_token):
        assert question == "What is a bubble?"
        on_token("Prices ")
        on_token("rise é [1].")
        return "Prices rise é [1].\n\nRetrieved sources:\n[1] paper.pdf"

    with patch("api.routes.chat.answer_question", side_effect=answer):
        with TestClient(app) as client:
            response = client.post("/api/v1/chat/stream", json={"question": "What is a bubble?"})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/x-ndjson")
    assert [json.loads(line) for line in response.iter_lines()] == [
        {"type": "token", "text": "Prices "},
        {"type": "token", "text": "rise é [1]."},
        {"type": "done", "answer": "Prices rise é [1].\n\nRetrieved sources:\n[1] paper.pdf"},
    ]


def test_first_token_is_available_before_generation_finishes():
    finish = Event()

    def answer(question, *, on_token):
        on_token("First")
        assert finish.wait(5), "The client did not receive the first token"
        return "First and last"

    async def consume():
        response = await stream_chat(ChatRequest(question="Question?"))
        stream = response.body_iterator
        try:
            first = await asyncio.wait_for(anext(stream), timeout=3)
            assert json.loads(first) == {"type": "token", "text": "First"}
            finish.set()
            final = await asyncio.wait_for(anext(stream), timeout=3)
            assert json.loads(final) == {"type": "done", "answer": "First and last"}
        finally:
            finish.set()
            await stream.aclose()

    with patch("api.routes.chat.answer_question", side_effect=answer):
        asyncio.run(consume())


def test_stream_preserves_partial_text_and_hides_internal_errors():
    def answer(question, *, on_token):
        on_token("Partial answer")
        raise ConnectionError("private service details")

    with patch("api.routes.chat.answer_question", side_effect=answer):
        with TestClient(app) as client:
            response = client.post("/api/v1/chat/stream", json={"question": "Question?"})
    assert [json.loads(line) for line in response.iter_lines()] == [
        {"type": "token", "text": "Partial answer"},
        {"type": "error", "message": "The answer service is unavailable"},
    ]


def test_stream_handles_answer_without_tokens_and_validates_question():
    with patch("api.routes.chat.answer_question", return_value="No evidence found."):
        with TestClient(app) as client:
            response = client.post("/api/v1/chat/stream", json={"question": "Question?"})
            assert response.json() == {"type": "done", "answer": "No evidence found."}
            assert client.post("/api/v1/chat/stream", json={"question": " "}).status_code == 422
