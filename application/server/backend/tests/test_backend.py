from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError as RedisConnectionError

from api.main import app
from core.clients.chroma import _create_client, get_chroma_client


def test_chroma_client_is_shared_across_concurrent_callers():
    _create_client.cache_clear()
    try:
        with patch("core.clients.chroma.chromadb.HttpClient") as factory:
            with ThreadPoolExecutor(max_workers=8) as pool:
                clients = list(pool.map(lambda _: get_chroma_client(), range(20)))
            assert all(client is factory.return_value for client in clients)
            factory.assert_called_once()
    finally:
        _create_client.cache_clear()


def test_failed_connection_can_be_retried():
    _create_client.cache_clear()
    try:
        with patch("core.clients.chroma.chromadb.HttpClient") as factory:
            expected = Mock()
            factory.side_effect = [ConnectionError("offline"), expected]
            try:
                get_chroma_client()
            except ConnectionError:
                pass
            else:
                raise AssertionError("The first connection should fail")
            assert get_chroma_client() is expected
            assert factory.call_count == 2
    finally:
        _create_client.cache_clear()


def test_health_routes_report_dependency_failures():
    with TestClient(app) as client:
        assert client.get("/api/health").json() == {"status": "ok"}
        with patch("api.routes.health.get_chroma_client") as chroma:
            assert client.get("/api/health/chroma").status_code == 200
            chroma.return_value.heartbeat.side_effect = ConnectionError("private details")
            response = client.get("/api/health/chroma")
            assert response.status_code == 503
            assert response.json() == {"detail": "ChromaDB unavailable"}
        with patch("api.routes.health.Redis.from_url") as redis:
            assert client.get("/api/health/redis").status_code == 200
            redis.side_effect = RedisConnectionError("private details")
            response = client.get("/api/health/redis")
            assert response.status_code == 503
            assert response.json() == {"detail": "Redis unavailable"}


def test_chat_route_returns_grounded_answer():
    with TestClient(app) as client:
        with patch("api.routes.chat.answer_question", return_value="An answer [1]") as answer:
            response = client.post(
                "/api/v1/chat", json={"question": "What is an economic bubble?"}
            )
        assert response.status_code == 200
        assert response.json() == {"answer": "An answer [1]"}
        answer.assert_called_once_with("What is an economic bubble?")


def test_chat_route_handles_dependency_failure():
    with TestClient(app) as client:
        with patch("api.routes.chat.answer_question", side_effect=ConnectionError("private details")):
            response = client.post("/api/v1/chat", json={"question": "What is a bubble?"})
    assert response.status_code == 503
    assert response.json() == {"detail": "The answer service is unavailable"}


def test_chat_route_rejects_blank_questions():
    with TestClient(app) as client:
        response = client.post("/api/v1/chat", json={"question": "   "})
        assert response.status_code == 422
