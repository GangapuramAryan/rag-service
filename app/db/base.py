"""SQLAlchemy foundations shared by every model.

- `Base` is the class all our ORM models inherit from. SQLAlchemy uses it to
  keep a registry of every table so it can create/query them.
- `TimestampMixin` adds two columns every table needs — a UUID primary key and
  a created_at timestamp — so we don't repeat them in each model.
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Uuid, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    # UUID primary key: non-sequential and non-guessable. `uuid.uuid4` generates
    # a random ID for each new row.
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    # Set automatically by the database when the row is inserted.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
