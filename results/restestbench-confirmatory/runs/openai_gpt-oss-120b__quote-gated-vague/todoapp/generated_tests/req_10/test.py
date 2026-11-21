import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    """Register a new user; raises for non‑200 responses."""
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()
    data = resp.json()
    return data["accessToken"]


def _create_todo(token: str, title: str) -> int:
    """Create a todo and return its generated ID."""
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    resp.raise_for_status()
    return resp.json()["id"]


def test_update_todo_with_mismatched_id_returns_bad_request():
    # Arrange: unique user credentials
    email = f"user-{uuid.uuid4()}@example.com"
    password = "Secret123!"

    # Register and obtain an auth token
    _register_user(email, password)
    token = _login_user(email, password)

    # Create a todo to have a valid ID
    original_id = _create_todo(token, "original title")

    # Act: attempt to update using a mismatched ID in the body
    mismatched_body_id = original_id + 999  # ensure it differs
    update_payload = {
        "id": mismatched_body_id,
        "title": "updated title",
        "isComplete": True,
    }
    resp = requests.put(
        f"{BASE_URL}/todos/{original_id}",
        json=update_payload,
        headers={"Authorization": f"Bearer {token}"},
    )

    # Assert: the API should respond with HTTP 400 Bad Request for the ID mismatch
    assert resp.status_code == 400
