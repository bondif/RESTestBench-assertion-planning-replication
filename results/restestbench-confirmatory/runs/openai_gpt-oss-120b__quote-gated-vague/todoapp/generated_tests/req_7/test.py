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
    # Registration should succeed (200). If it does not, the test cannot continue.
    resp.raise_for_status()


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()
    data = resp.json()
    # The spec defines the token field name as `accessToken`.
    return data["accessToken"]


def test_delete_nonexistent_todo_returns_failing_response():
    """
    Deleting a non‑existent todo should return a failing response (status >= 400).
    """
    # ----- Arrange -----------------------------------------------------------
    # Create a unique user so the test is isolated.
    unique_email = f"test-{uuid.uuid4()}@example.com"
    password = "Password123!"

    _register_user(unique_email, password)
    token = _login_user(unique_email, password)

    headers = {"Authorization": f"Bearer {token}"}

    # Choose an ID that is highly unlikely to exist.
    nonexistent_id = 999_999

    # ----- Act ---------------------------------------------------------------
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{nonexistent_id}",
        headers=headers,
    )

    # ----- Assert -------------------------------------------------------------
    # The requirement states that deleting a non‑existent todo returns a failing response.
    # We assert that the HTTP status code indicates failure (i.e., 4xx or 5xx).
    assert delete_resp.status_code >= 400, (
        f"Expected a failing status code for non‑existent todo deletion, "
        f"got {delete_resp.status_code}"
    )
