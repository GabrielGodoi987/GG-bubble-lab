"""Settings loaded from the environment or the backend's .env file."""

from functools import cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    chroma_host: str = "127.0.0.1"
    chroma_port: int = Field(default=8001, ge=1, le=65535)
    chroma_ssl: bool = False
    redis_url: str = "redis://127.0.0.1:6379/0"
    ollama_base_url: str = "http://127.0.0.1:11434"
    embedding_model: str = "bge-m3:latest"
    qwen_model: str = "qwen2.5:1.5b"
    generation_max_tokens: int = Field(default=512, ge=1)


@cache
def get_settings() -> Settings:
    return Settings()
