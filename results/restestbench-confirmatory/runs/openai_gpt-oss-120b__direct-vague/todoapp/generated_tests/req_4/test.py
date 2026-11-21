import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Login response is not a JSON object"
    assert "accessToken" in data, "accessToken missing in login response"
    assert isinstance(data["accessToken"], str), "accessToken is not a string"
    return data["accessToken"]


def _create_todo(token: str, title: str) -> int:
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers=headers,
    )
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo = resp.json()
    assert isinstance(todo, dict), "Create todo response is not a JSON object"
    assert "id" in todo and isinstance(todo["id"], int), "Created todo missing integer id"
    assert todo.get("title") == title, "Created todo title mismatch"
    return todo["id"]


def _delete_todo(token: str, todo_id: int) -> None:
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert resp.status_code == 200, f"Todo deletion failed: {resp.text}"


def test_get_nonexistent_todo_returns_404():
    # Arrange: create a unique user
    unique_id = uuid.uuid4().hex
    email = f"test_user_{unique_id}@example.com"
    password = "TestPassword123!"

    _register_user(email, password)
    token = _login_user(email, password)

    # Act: create a todo, then delete it to guarantee non‑existence
    todo_id = _create_todo(token, "Temporary Todo")
    _delete_todo(token, todo_id)

    # Assert: fetching the deleted todo returns 404
    headers = {"Authorization": f"Bearer {token}"}
    get_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert get_resp.status_code == 404, f"Expected 404, got {get_resp.status_code}: {get_resp.text}"
