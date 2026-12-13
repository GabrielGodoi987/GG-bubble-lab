"""Cached Qwen chat model configuration."""

from functools import cache

from langchain_ollama import ChatOllama

from core.config import get_settings


@cache
def get_qwen_model() -> ChatOllama:
    settings = get_settings()
    return ChatOllama(model=settings.qwen_model, base_url=settings.ollama_base_url)
