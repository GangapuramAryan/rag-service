"""The QueryLog model — one row per question asked.

Stores the question, the generated answer, and the source citations (which
document and which pages the answer came from). This powers the query-history
feature, makes every answer auditable, and feeds rate limiting (counting a
user's recent queries).
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import JSON, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.user import User


class QueryLog(Base, TimestampMixin):
    __tablename__ = "query_logs"

    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)

    # Structured citations, e.g.
    # [{"document_id": "...", "filename": "paper.pdf", "page": 3}, ...]
    sources: Mapped[list | None] = mapped_column(JSON, nullable=True)

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"), index=True
    )
    user: Mapped[User] = relationship(back_populates="query_logs")
