"""Database connection and session handling.

- `engine` is the actual connection to the database.
- `SessionLocal` produces short-lived Session objects — one per request.
- `get_db()` is a FastAPI dependency: it hands a session to an endpoint and
  guarantees the session is closed afterward, even if the endpoint errors.
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

# SQLite needs this one flag to work with a web server's threads.
# For PostgreSQL it's not needed, so we only add it for SQLite URLs.
connect_args = (
    {"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {}
)

engine = create_engine(settings.database_url, connect_args=connect_args)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
