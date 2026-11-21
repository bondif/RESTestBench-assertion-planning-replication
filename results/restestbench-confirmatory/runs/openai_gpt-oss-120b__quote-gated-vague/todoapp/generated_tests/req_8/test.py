import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> requests.Response:
    """Register a new user."""
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )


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
    """Create a todo and return its ID."""
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    resp.raise_for_status()
    return resp.json()["id"]


def delete_todo(token: str, todo_id: int) -> requests.Response:
    """Attempt to delete a todo."""
    return requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def _unique_email() -> str:
    """Generate a unique email address for testing."""
    return f"test-{uuid.uuid4()}@example.com"


def _default_password() -> str:
    """Return a constant password for test users."""
    return "Password123!"


def test_user_cannot_delete_another_users_todo():
    """
    Verify that a user cannot delete a todo that belongs to a different user.
    The API should respond with a 404 status code (not found / not owned).
    """

    # Arrange – create two distinct users
    email_a = _unique_email()
    email_b = _unique_email()
    password = _default_password()

    # Register both users
    assert register_user(email_a, password).status_code == 200
    assert register_user(email_b, password).status_code == 200

    # Log them in to obtain JWT tokens
    token_a = login_user(email_a, password)
    token_b = login_user(email_b, password)

    # User A creates a todo
    todo_id = create_todo(token_a, "User A's todo")

    # Act – User B attempts to delete User A's todo
    delete_resp = delete_todo(token_b, todo_id)

    # Assert – deletion must not succeed (cannot delete another user's todo)
    assert delete_resp.status_code == 404
