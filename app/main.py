"""FastAPI application entry point.

Exposes a /health check plus all versioned API routes (auth, keys, and more to
come) mounted under /api/v1.
"""

from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import settings

app = FastAPI(title=settings.app_name)

app.include_router(api_router)


@app.get("/health")
def health_check():
    """Simple liveness check — returns 200 if the service is running."""
    return {"status": "ok", "service": settings.app_name}
