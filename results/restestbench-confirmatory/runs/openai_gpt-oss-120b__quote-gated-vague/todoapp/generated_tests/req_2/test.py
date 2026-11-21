import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    """Register a new user; raises for non‑200 responses."""
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )
    resp.raise_for_status()


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=5,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["accessToken"]


def test_create_todo_without_title_returns_validation_error():
    """
    Creating a todo without a title should return a validation error (HTTP 400).
    """
    # Arrange – create a unique user and obtain an auth token
    email = f"test-{uuid.uuid4()}@example.com"
    password = "Password123!"
    _register_user(email, password)
    token = _login_user(email, password)

    # Act – attempt to create a todo with an empty payload (no title)
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={},  # missing required 'title' field
        headers=headers,
        timeout=5,
    )

    # Assert – the API returns a validation error (400) and includes an errors object
    assert resp.status_code == 400, "Expected HTTP 400 Bad Request for missing title"
    body = resp.json()
    # The presence of an 'errors' field is part of the ValidationProblemDetails schema
    assert isinstance(body, dict), "Response body should be JSON object"
    assert "errors" in body, "Validation response should contain an 'errors' field"
