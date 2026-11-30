"""End-to-end tests for the authentication API."""
from fastapi.testclient import TestClient

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
REFRESH = "/api/v1/auth/refresh"
ME = "/api/v1/auth/me"
LOGOUT = "/api/v1/auth/logout"

STUDENT = {
    "email": "alice@example.com",
    "password": "password123",
    "full_name": "Alice Student",
    "role": "student",
}


def _register(client: TestClient, payload: dict | None = None):
    return client.post(REGISTER, json=payload or STUDENT)


def _login(client: TestClient, email: str = STUDENT["email"], password: str = STUDENT["password"]):
    return client.post(LOGIN, json={"email": email, "password": password})


def test_register_creates_user_with_role(client: TestClient) -> None:
    response = _register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "alice@example.com"
    assert body["role"] == "student"
    assert "password" not in body and "password_hash" not in body


def test_register_is_case_insensitive_and_rejects_duplicates(client: TestClient) -> None:
    _register(client)
    duplicate = _register(client, {**STUDENT, "email": "ALICE@example.com"})
    assert duplicate.status_code == 409


def test_register_validates_payload(client: TestClient) -> None:
    assert _register(client, {**STUDENT, "role": "admin"}).status_code == 422
    assert _register(client, {**STUDENT, "password": "short"}).status_code == 422
    assert _register(client, {**STUDENT, "email": "not-an-email"}).status_code == 422


def test_login_then_me(client: TestClient) -> None:
    _register(client)
    tokens = _login(client).json()
    assert tokens["role"] == "student"

    response = client.get(ME, headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "alice@example.com"
    assert body["profile"] == {"roll_number": None, "batch": None, "program": None}


def test_login_with_wrong_password_is_unauthorized(client: TestClient) -> None:
    _register(client)
    assert _login(client, password="wrong-password").status_code == 401


def test_me_requires_a_token(client: TestClient) -> None:
    assert client.get(ME).status_code == 401
    assert client.get(ME, headers={"Authorization": "Bearer not-a-jwt"}).status_code == 401


def test_refresh_issues_new_tokens(client: TestClient) -> None:
    _register(client)
    tokens = _login(client).json()
    response = client.post(REFRESH, json={"refresh_token": tokens["refresh_token"]})
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_refresh_rejects_an_access_token(client: TestClient) -> None:
    _register(client)
    tokens = _login(client).json()
    response = client.post(REFRESH, json={"refresh_token": tokens["access_token"]})
    assert response.status_code == 401


def test_logout_returns_no_content(client: TestClient) -> None:
    _register(client)
    tokens = _login(client).json()
    response = client.post(
        LOGOUT, headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    assert response.status_code == 204
