"""The Document model — one row per PDF a user uploads.

`status` tracks the ingestion lifecycle because embedding a PDF takes time and
happens in the background: uploaded -> processing -> ready (or failed).
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.user import User


class Document(Base, TimestampMixin):
    __tablename__ = "documents"

    filename: Mapped[str] = mapped_column(String(512))
    status: Mapped[str] = mapped_column(String(32), default="uploaded")

    # The owner of this document. This foreign key is what enforces
    # multi-tenancy: a document belongs to exactly one user.
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"), index=True
    )
    owner: Mapped[User] = relationship(back_populates="documents")
