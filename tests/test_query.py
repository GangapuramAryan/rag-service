"""Tests for the query endpoint and history."""


def test_query_without_documents(auth_client):
    resp = auth_client.post("/api/v1/query", json={"question": "Anything?"})
    assert resp.status_code == 200
    body = resp.json()
    assert "answer" in body
    assert body["sources"] == []


def test_query_with_document_returns_citation(auth_client):
    auth_client.post(
        "/api/v1/documents",
        files={"file": ("paper.pdf", b"%PDF-1.4", "application/pdf")},
    )
    resp = auth_client.post(
        "/api/v1/query", json={"question": "Summarize the paper"}
    )
    assert resp.status_code == 200
    sources = resp.json()["sources"]
    # A ready document should produce at least one citation.
    assert len(sources) >= 1
    assert sources[0]["filename"] == "paper.pdf"


def test_query_is_logged_to_history(auth_client):
    auth_client.post("/api/v1/query", json={"question": "First question"})
    auth_client.post("/api/v1/query", json={"question": "Second question"})

    history = auth_client.get("/api/v1/query/history")
    assert history.status_code == 200
    questions = [entry["question"] for entry in history.json()]
    assert "First question" in questions
    assert "Second question" in questions
