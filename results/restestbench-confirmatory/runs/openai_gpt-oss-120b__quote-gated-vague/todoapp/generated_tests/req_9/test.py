import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> None:
    """Register a new user."""
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "accessToken" in data, "Login response missing accessToken"
    return data["accessToken"]


def create_todo(token: str, title: str, is_complete: bool = False) -> int:
    """Create a todo and return its ID."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title, "isComplete": is_complete},
        headers=headers,
    )
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo = resp.json()
    assert "id" in todo, "Created todo missing id"
    return todo["id"]


def update_todo(token: str, todo_id: int, title: str, is_complete: bool) -> None:
    """Update a todo."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"id": todo_id, "title": title, "isComplete": is_complete},
        headers=headers,
    )
    assert resp.status_code == 200, f"Todo update failed: {resp.text}"


def get_todo(token: str, todo_id: int) -> dict:
    """Retrieve a todo by ID."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert resp.status_code == 200, f"Get todo failed: {resp.text}"
    return resp.json()


def test_update_todo_changes_fields():
    """
    Updating a todo correctly changes its fields.
    """
    # Arrange: register and authenticate a user
    email = f"user_{uuid.uuid4()}@example.com"
    password = "Password123!"
    register_user(email, password)
    token = login_user(email, password)

    # Arrange: create an initial todo
    original_title = "Original Title"
    todo_id = create_todo(token, title=original_title, is_complete=False)

    # Act: update the todo's fields
    updated_title = "Updated Title"
    updated_is_complete = True
    update_todo(token, todo_id, title=updated_title, is_complete=updated_is_complete)

    # Assert: the todo reflects the updated fields
    todo = get_todo(token, todo_id)
    assert todo["title"] == updated_title, "Todo title was not updated"
    assert todo["isComplete"] == updated_is_complete, "Todo isComplete flag was not updated"
