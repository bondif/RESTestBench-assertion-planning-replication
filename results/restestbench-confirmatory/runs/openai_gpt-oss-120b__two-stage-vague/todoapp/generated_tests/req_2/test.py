import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    """Register a new user; raises if registration fails."""
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    # 200 is the success code according to the spec; any other response is unexpected for the test setup.
    resp.raise_for_status()


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()
    data = resp.json()
    return data["accessToken"]  # schema guarantees this field


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_create_todo_without_title_returns_validation_error():
    """
    Creating a todo via POST /todos without the required 'title' field
    should return a 400 Bad Request with a ValidationProblemDetails response body.
    """
    # ----- Arrange ---------------------------------------------------------
    # Use a fresh email each run to avoid conflicts.
    unique_email = f"user-{uuid.uuid4()}@example.com"
    password = "Secret123!"

    _register_user(unique_email, password)
    token = _login_user(unique_email, password)
    headers = _auth_headers(token)

    # Payload missing the required 'title' field.
    payload = {"isComplete": False}

    # ----- Act -------------------------------------------------------------
    response = requests.post(f"{BASE_URL}/todos", json=payload, headers=headers)

    # ----- Assert ----------------------------------------------------------
    # Expected status code per the requirement.
    assert response.status_code == 400

    # The body should conform to the ValidationProblemDetails schema.
    body = response.json()
    assert isinstance(body, dict)

    for key in ("type", "title", "status", "errors"):
        assert key in body, f"Missing expected key '{key}' in validation problem details"

    # The 'status' field inside the body should reflect the HTTP status.
    assert body["status"] == 400
