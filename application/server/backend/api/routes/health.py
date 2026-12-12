import logging

from fastapi import APIRouter, HTTPException
from redis import Redis
from redis.exceptions import RedisError

from core.clients import get_chroma_client
from core.config import get_settings

router = APIRouter(tags=["health"])
logger = logging.getLogger(__name__)


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/chroma", responses={503: {"description": "ChromaDB unavailable"}})
def chroma_health() -> dict[str, str]:
    try:
        get_chroma_client().heartbeat()
    except Exception as exc:
        logger.warning("Failed to connect to ChromaDB", exc_info=True)
        raise HTTPException(status_code=503, detail="ChromaDB unavailable") from exc
    return {"status": "ok"}


@router.get("/health/redis", responses={503: {"description": "Redis unavailable"}})
def redis_health() -> dict[str, str]:
    try:
        with Redis.from_url(
            get_settings().redis_url, socket_connect_timeout=2, socket_timeout=2
        ) as client:
            client.ping()
    except RedisError as exc:
        logger.warning("Failed to connect to Redis", exc_info=True)
        raise HTTPException(status_code=503, detail="Redis unavailable") from exc
    return {"status": "ok"}
