"""Aggregates all v1 routes under the /api/v1 prefix."""

from fastapi import APIRouter

from app.api.v1.routes import auth, documents, keys, query

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(keys.router)
api_router.include_router(documents.router)
api_router.include_router(query.router)
