"""The User model — one row per registered person.

Everything else in the system (documents, API keys, query logs) belongs to a
user, so this is the anchor table.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    # Imported only for type hints, not at runtime, to avoid circular imports.
    from app.models.api_key import ApiKey
    from app.models.document import Document
    from app.models.query_log import QueryLog


class User(Base, TimestampMixin):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    # We store a bcrypt hash of the password, never the password itself.
    hashed_password: Mapped[str] = mapped_column(String(255))

    # Navigation to a user's related rows. `cascade="all, delete-orphan"` means
    # deleting a user also deletes their documents, keys, and logs.
    documents: Mapped[list[Document]] = relationship(
        back_populates="owner", cascade="all, delete-orphan"
    )
    api_keys: Mapped[list[ApiKey]] = relationship(
        back_populates="owner", cascade="all, delete-orphan"
    )
    query_logs: Mapped[list[QueryLog]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
