"""Tests for document upload, listing, and tenant isolation."""


def _upload(client, filename="paper.pdf"):
    return client.post(
        "/api/v1/documents",
        files={"file": (filename, b"%PDF-1.4 test", "application/pdf")},
    )


def test_upload_and_list(auth_client):
    resp = _upload(auth_client)
    assert resp.status_code == 201
    assert resp.json()["filename"] == "paper.pdf"

    listing = auth_client.get("/api/v1/documents")
    assert listing.status_code == 200
    docs = listing.json()
    assert len(docs) == 1
    # After the background task runs, the document should be processed.
    assert docs[0]["status"] in {"uploaded", "processing", "ready"}


def test_upload_requires_auth(client):
    resp = _upload(client)
    assert resp.status_code == 401


def test_documents_are_isolated_per_user(client):
    # User A uploads a document.
    client.post(
        "/api/v1/auth/signup",
        json={"email": "a@example.com", "password": "supersecret1"},
    )
    tok_a = client.post(
        "/api/v1/auth/login",
        data={"username": "a@example.com", "password": "supersecret1"},
    ).json()["access_token"]
    client.post(
        "/api/v1/documents",
        files={"file": ("a.pdf", b"%PDF-1.4", "application/pdf")},
        headers={"Authorization": f"Bearer {tok_a}"},
    )

    # User B should see none of user A's documents.
    client.post(
        "/api/v1/auth/signup",
        json={"email": "b@example.com", "password": "supersecret2"},
    )
    tok_b = client.post(
        "/api/v1/auth/login",
        data={"username": "b@example.com", "password": "supersecret2"},
    ).json()["access_token"]
    listing = client.get(
        "/api/v1/documents", headers={"Authorization": f"Bearer {tok_b}"}
    )
    assert listing.status_code == 200
    assert listing.json() == []
