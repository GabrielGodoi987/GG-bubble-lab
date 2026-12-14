"""Cached Ollama embedding model configuration."""

from functools import cache

from ollama import Client

from core.config import get_settings


class EmbeddingModel:
    def __init__(self, base_url: str, model: str) -> None:
        self.client = Client(host=base_url, timeout=120.0)
        self.model = model

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        # Reject inputs beyond the model context instead of silently losing text.
        response = self.client.embed(model=self.model, input=texts, truncate=False)
        return response.embeddings
    
    def question_embedding(self, question: str) -> list[float]:
        response = self.client.embed(model=self.model, input=[question], truncate=False)
        return response.embeddings[0]


@cache
def get_embedding_model() -> EmbeddingModel:
    settings = get_settings()
    return EmbeddingModel(settings.ollama_base_url, settings.embedding_model)
