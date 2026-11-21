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
    # Registration must succeed for the test to proceed
    assert resp.status_code == 200, f"Registration failed: {resp.text}"


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    # The token is required for subsequent calls
    assert "accessToken" in data, "Login response missing accessToken"
    return data["accessToken"]


def _create_todo(token: str, title: str) -> int:
    """Create a todo and return its ID."""
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo = resp.json()
    # Structural precondition: the created object must contain an ID
    assert "id" in todo, "Created todo does not contain an id"
    return todo["id"]


def _delete_todo(token: str, todo_id: int) -> None:
    """Delete a todo; asserts that the operation reports success."""
    resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, f"Todo deletion failed: {resp.text}"


def _get_todo(token: str, todo_id: int) -> requests.Response:
    """Retrieve a todo; returns the raw response for inspection."""
    return requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def test_deleting_a_todo_removes_it_from_the_database():
    """
    Scenario: Deleting a todo removes it from the database.
    Steps:
      1. Register and log in a new user.
      2. Create a todo.
      3. Delete the created todo.
      4. Attempt to retrieve the deleted todo and expect a 404 response.
    """
    # 1. Register & login
    unique_email = f"user-{uuid.uuid4()}@example.com"
    password = "TestPassword123!"
    _register_user(unique_email, password)
    token = _login_user(unique_email, password)

    # 2. Create a todo
    todo_id = _create_todo(token, title="Sample todo for deletion test")

    # 3. Delete the todo
    _delete_todo(token, todo_id)

    # 4. Verify the todo is no longer present (assertion from the requirement)
    get_resp = _get_todo(token, todo_id)
    assert get_resp.status_code == 404, (
        f"Expected 404 after deletion, got {get_resp.status_code}: {get_resp.text}"
    )
