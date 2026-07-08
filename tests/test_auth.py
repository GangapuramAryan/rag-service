"""Tests for signup, login, and token-protected access."""


def test_signup_returns_user_without_password(client):
    resp = client.post(
        "/api/v1/auth/signup",
        json={"email": "new@example.com", "password": "supersecret1"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "new@example.com"
    assert "id" in body
    # The password/hash must never appear in the response.
    assert "password" not in body
    assert "hashed_password" not in body


def test_duplicate_signup_is_rejected(client):
    payload = {"email": "dupe@example.com", "password": "supersecret1"}
    client.post("/api/v1/auth/signup", json=payload)
    resp = client.post("/api/v1/auth/signup", json=payload)
    assert resp.status_code == 409


def test_login_then_access_me(client):
    client.post(
        "/api/v1/auth/signup",
        json={"email": "me@example.com", "password": "supersecret1"},
    )
    login = client.post(
        "/api/v1/auth/login",
        data={"username": "me@example.com", "password": "supersecret1"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert me.status_code == 200
    assert me.json()["email"] == "me@example.com"


def test_login_with_wrong_password_fails(client):
    client.post(
        "/api/v1/auth/signup",
        json={"email": "wp@example.com", "password": "supersecret1"},
    )
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": "wp@example.com", "password": "WRONGPASS"},
    )
    assert resp.status_code == 401


def test_me_requires_authentication(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401
