import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    """Register a new user."""
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )
    # 200 is success per OpenAPI; any other status means the test cannot continue.
    assert resp.status_code == 200, f"User registration failed: {resp.status_code}"


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert resp.status_code == 200, f"Login failed: {resp.status_code}"
    data = resp.json()
    token = data.get("accessToken")
    assert token, "Login response missing accessToken"
    return token


def test_update_nonexistent_todo_returns_404():
    """
    An authenticated user sending a PUT request to /todos/{id} with an ID that does not exist
    receives a 404 Not Found response, and the response does not contain a TodoItem payload.
    """
    # ----- Arrange -----------------------------------------------------------
    # Create a unique user for isolation.
    unique_id = uuid.uuid4().hex
    email = f"user_{unique_id}@example.com"
    password = "TestPassword123!"

    _register_user(email, password)
    token = _login_user(email, password)

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # Choose an ID that is highly unlikely to exist.
    nonexistent_id = 999_999_999

    # Payload that would be valid for an existing TodoItem.
    payload = {"title": "Non‑existent todo", "isComplete": False}

    # ----- Act ---------------------------------------------------------------
    resp = requests.put(
        f"{BASE_URL}/todos/{nonexistent_id}",
        json=payload,
        headers=headers,
        timeout=5,
    )

    # ----- Assert ------------------------------------------------------------
    # Expected status code per requirement.
    assert resp.status_code == 404, f"Expected 404, got {resp.status_code}"

    # The response must not contain a TodoItem JSON payload.
    # If the response is JSON, ensure it does not have the required TodoItem fields.
    content_type = resp.headers.get("Content-Type", "")
    if "application/json" in content_type.lower():
        try:
            body = resp.json()
        except ValueError:
            # Not valid JSON – acceptable.
            body = None

        if isinstance(body, dict):
            # TodoItem schema requires at least 'title' (and optionally 'id').
            # The absence of both indicates no TodoItem payload.
            has_title = "title" in body
            has_id = "id" in body
            assert not (has_title and has_id), "Response should not contain a TodoItem payload"
