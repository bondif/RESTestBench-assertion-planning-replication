```python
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
    assert resp.status_code == 200, f"Login failed for {email}"
    data = resp.json()
    return data["accessToken"]


def create_todo(token: str, title: str) -> dict:
    """Create a todo for the authenticated user and return the created object."""
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, "Todo creation failed"
    return resp.json()


def get_todo(token: str, todo_id: int) -> requests.Response:
    """GET a specific todo."""
    return requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def update_todo(token: str, todo_id: int, payload: dict) -> requests.Response:
    """PUT (update) a specific todo."""
    return requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )


def delete_todo(token: str, todo_id: int) -> requests.Response:
    """DELETE a specific todo."""
    return requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def list_todos(token: str) -> list:
    """GET all todos for the authenticated user."""
    resp = requests.get(
        f"{BASE_URL}/todos",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, "Listing todos failed"
    return resp.json()


def random_email() -> str:
    return f"user_{uuid.uuid4()}@example.com"


@pytest.mark.integration
def test_user_cannot_access_another_users_todo():
    """
    Users must not be able to access, modify, or delete todos that belong to other users.
    The test covers the four claims defined in the planned assertions.
    """
    # ----- Arrange ---------------------------------------------------------
    password = "Password123!"

    # Create two distinct users
    user1_email = random_email()
    user2_email = random_email()

    # Register both users
    assert register_user(user1_email, password).status_code == 200
    assert register_user(user2_email, password).status_code == 200

    # Login both users and obtain JWTs
    token_user1 = login_user(user1_email, password)
    token_user2 = login_user(user2_email,
