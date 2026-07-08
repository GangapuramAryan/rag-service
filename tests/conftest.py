"""Shared pytest fixtures.

Tests run against a throwaway SQLite file (set via DATABASE_URL *before* the app
is imported, so the app's engine and background tasks all use it) and a temp
upload folder. Redis isn't required — the cache/rate-limit layer degrades
gracefully when it's absent, so tests run without it.
"""

import os
import tempfile

import pytest

# Must be set before importing anything from app.* so settings pick them up.
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"
os.environ["STORAGE_DIR"] = tempfile.mkdtemp()

from fastapi.testclient import TestClient  # noqa: E402

import app.models  # noqa: E402,F401  (registers tables)
from app.db.base import Base  # noqa: E402
from app.db.session import engine  # noqa: E402
from app.main import app as fastapi_app  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_db():
    """Give every test a clean schema."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(fastapi_app) as c:
        yield c


@pytest.fixture
def auth_client(client):
    """A client already signed up and logged in, with the token attached."""
    client.post(
        "/api/v1/auth/signup",
        json={"email": "test@example.com", "password": "supersecret1"},
    )
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": "test@example.com", "password": "supersecret1"},
    )
    token = resp.json()["access_token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    return client
