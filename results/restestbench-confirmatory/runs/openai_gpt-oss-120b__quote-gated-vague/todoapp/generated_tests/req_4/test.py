import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> requests.Response:
    """Register a new user."""
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload)


def login_user(email: str, password: str) -> requests.Response:
    """Login and obtain an access token."""
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload)


def create_todo(token: str, title: str) -> requests.Response:
    """Create a new todo item."""
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    return requests.post(url, json=payload, headers=headers)


def delete_todo(token: str, todo_id: int) -> requests.Response:
    """Delete a todo item."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(url, headers=headers)


def get_todo(token: str, todo_id: int) -> requests.Response:
    """Retrieve a todo item by ID."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers)


def test_get_nonexistent_todo_returns_404():
    # ---------- Arrange ----------
    # 1. Register a unique user
    unique_email = f"user-{uuid.uuid4()}@example.com"
    password = "TestPassword123!"
    reg_resp = register_user(unique_email, password)
    assert reg_resp.status_code == 200, "User registration should succeed"

    # 2. Login to obtain JWT token
    login_resp = login_user(unique_email, password)
    assert login_resp.status_code == 200, "Login should succeed"
    token = login_resp.json().get("accessToken")
    assert token, "Login response must contain an access token"

    # 3. Create a todo so we have a known ID
    create_resp = create_todo(token, "Temporary todo")
    assert create_resp.status_code == 201, "Todo creation should succeed"
    todo_id = create_resp.json().get("id")
    assert isinstance(todo_id, int), "Created todo must have an integer ID"

    # 4. Delete the todo to guarantee it no longer exists
    delete_resp = delete_todo(token, todo_id)
    assert delete_resp.status_code == 200, "Todo deletion should succeed"

    # ---------- Act ----------
    get_resp = get_todo(token, todo_id)

    # ---------- Assert ----------
    # Expected behavior per requirement: non‑existent todo returns 404
    assert get_resp.status_code == 404, "Getting a non‑existent todo should return 404 Not Found"
