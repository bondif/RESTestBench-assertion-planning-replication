import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> None:
    """Register a new user; raises for unexpected status codes."""
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )
    # The API spec defines a 200 response for successful registration.
    resp.raise_for_status()


def login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=5,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["accessToken"]  # per AccessTokenResponse schema


@pytest.mark.integration
def test_update_nonexistent_todo_returns_404():
    # Arrange: create a unique user and obtain an auth token
    unique_email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"
    register_user(unique_email, password)
    token = login_user(unique_email, password)

    headers = {"Authorization": f"Bearer {token}"}
    # Use an ID that is highly unlikely to exist
    nonexistent_id = 999_999

    # Act: attempt to update the non‑existent todo
    update_payload = {"title": "Should not exist", "isComplete": True}
    resp = requests.put(
        f"{BASE_URL}/todos/{nonexistent_id}",
        json=update_payload,
        headers=headers,
        timeout=5,
    )

    # Assert: the API must respond with 404 Not Found
    assert resp.status_code == 404
