"""Request/response shapes for API-key endpoints."""

import uuid
from datetime import datetime

from pydantic import BaseModel


class ApiKeyCreate(BaseModel):
    # A human-friendly label so users can tell their keys apart.
    name: str


class ApiKeyRead(BaseModel):
    id: uuid.UUID
    name: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ApiKeyCreated(ApiKeyRead):
    # The raw key — returned exactly once, at creation time. After this it is
    # unrecoverable because we only store its hash.
    api_key: str
