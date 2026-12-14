from fastapi import FastAPI

from api.routes.chat import router as chat_router
from api.routes.health import health
from api.routes.health import router as health_router

app = FastAPI(title="Bubble Lab", version="0.1.0")
app.include_router(health_router, prefix="/api/v1", tags=["health"])
app.include_router(chat_router, prefix="/api/v1")
# Kept for compatibility with the address used by the first frontend version.
app.include_router(health_router, prefix="/api", include_in_schema=False)


@app.get("/health", include_in_schema=False)
async def root_health() -> dict[str, str]:
    """Support probes using the unprefixed health endpoint."""
    return health()
