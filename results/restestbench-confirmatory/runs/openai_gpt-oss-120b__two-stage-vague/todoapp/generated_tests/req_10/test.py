import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> None:
    """Register a new user; raises for non‑200 responses."""
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()


def login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()
    data = resp.json()
    return data["accessToken"]


def create_todo(token: str, title: str) -> int:
    """Create a todo and return its generated ID."""
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    resp.raise_for_status()
    return resp.json()["id"]


def update_todo(token: str, path_id: int, payload: dict) -> requests.Response:
    """Send a PUT request to update a todo."""
    return requests.put(
        f"{BASE_URL}/todos/{path_id}",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )


def test_update_todo_id_mismatch():
    # Arrange – create a fresh user and obtain an auth token
    email = f"test-{uuid.uuid4()}@example.com"
    password = "Secret123!"
    register_user(email, password)
    token = login_user(email, password)

    # Arrange – create a todo to have a valid ID
    original_id = create_todo(token, title="original todo")

    # Act – attempt to update with a mismatched ID in the body
    mismatched_id = original_id + 9999  # ensure it differs
    payload = {
        "id": mismatched_id,          # ID that does NOT match the path
        "title": "updated title",
        "isComplete": True,
    }
    response = update_todo(token, path_id=original_id, payload=payload)

    # Assert – the API must respond with HTTP 400 Bad Request for the ID mismatch
    assert response.status_code == 400
