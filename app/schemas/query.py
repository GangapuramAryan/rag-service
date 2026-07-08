"""Request/response shapes for query endpoints."""

import uuid
from datetime import datetime

from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str


class Source(BaseModel):
    document_id: str
    filename: str
    page: int


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]


class QueryLogRead(BaseModel):
    id: uuid.UUID
    question: str
    answer: str
    sources: list[Source] | None
    created_at: datetime

    model_config = {"from_attributes": True}
