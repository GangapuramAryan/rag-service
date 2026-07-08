"""The ApiKey model — one row per API key a user generates.

API keys let a user's own programs call the service without logging in with a
password each time. We store only a hash of the key (like a password), so the
raw key is shown to the user exactly once, at creation.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.user import User


class ApiKey(Base, TimestampMixin):
    __tablename__ = "api_keys"

    # A human-friendly label, e.g. "my laptop script".
    name: Mapped[str] = mapped_column(String(100))
    hashed_key: Mapped[str] = mapped_column(String(255), unique=True, index=True)

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"), index=True
    )
    owner: Mapped[User] = relationship(back_populates="api_keys")
