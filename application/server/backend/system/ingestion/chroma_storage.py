"""Store embeddings with deterministic IDs and detect complete documents."""

import hashlib
import json

from langchain_core.documents import Document

from core.clients.chroma import get_chroma_client
from core.config import get_settings

COLLECTION_NAME = "bubble_lab_documents"
CHUNKING_VERSION = "chars-500-overlap-250-v2"


def document_key(document: Document) -> str:
    """Identify a source, its content and the embedding configuration."""
    payload = json.dumps(
        [document.metadata.get("source", ""), document.metadata.get("page"), document.page_content,
         get_settings().embedding_model, CHUNKING_VERSION],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def chunk_ids(key: str, count: int) -> list[str]:
    return [f"{key}:{index}" for index in range(count)]


def get_collection():
    return get_chroma_client().get_or_create_collection(name=COLLECTION_NAME)


def document_is_stored(collection, key: str, chunk_count: int) -> bool:
    if chunk_count == 0:
        return False
    expected = chunk_ids(key, chunk_count)
    # Chroma servers have a maximum request size; check IDs in bounded batches.
    for start in range(0, len(expected), 1000):
        ids = expected[start : start + 1000]
        if set(collection.get(ids=ids, include=[])['ids']) != set(ids):
            return False
    return True


def store_embeddings(collection, key: str, embedded_chunks: list[tuple[Document, list[float]]]) -> None:
    """Upsert deterministic chunk IDs so interrupted writes are safe to retry."""
    ids = chunk_ids(key, len(embedded_chunks))
    for start in range(0, len(ids), 100):
        batch = embedded_chunks[start : start + 100]
        metadata = []
        for document, _ in batch:
            values = {
                str(k): v if isinstance(v, (str, int, float, bool)) else json.dumps(v, ensure_ascii=False, default=str)
                for k, v in document.metadata.items() if v is not None
            }
            values["document_key"] = key
            values["chunk_index"] = start + len(metadata)
            metadata.append(values)
        collection.upsert(
            ids=ids[start : start + len(batch)],
            documents=[document.page_content for document, _ in batch],
            embeddings=[vector for _, vector in batch],
            metadatas=metadata,
        )
