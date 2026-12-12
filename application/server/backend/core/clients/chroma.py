"""One Chroma HTTP client per process, created only on first use."""

from functools import cache
from threading import Lock

import chromadb
from chromadb.api import ClientAPI
from chromadb.config import Settings as ChromaSettings

from core.config import get_settings

_client_lock = Lock()


@cache
def _create_client() -> ClientAPI:
    settings = get_settings()
    return chromadb.HttpClient(
        host=settings.chroma_host,
        port=settings.chroma_port,
        ssl=settings.chroma_ssl,
        settings=ChromaSettings(anonymized_telemetry=False),
    )


def get_chroma_client() -> ClientAPI:
    """Reuse the connection across the API, scripts, and the future RAG pipeline.

    The lock prevents concurrent creations on first access. A connection
    failure is not cached: the next call tries again. Run this from the
    backend directory. With multiple workers, each process keeps its own
    client, all connected to the same Docker server.
    """
    with _client_lock:
        return _create_client()
