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
    token = data["accessToken"]
    assert isinstance(token, str) and token, "accessToken is not a non‑empty string"
    return token


def _create_todo(token: str, title: str, is_complete: bool = False) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title, "isComplete": is_complete},
        headers=headers,
    )
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo = resp.json()
    assert isinstance(todo, dict), "Created todo response is not a JSON object"
    for field in ("id", "title", "isComplete"):
        assert field in todo, f"Field '{field}' missing in created todo"
    assert isinstance(todo["id"], int), "Todo id is not an integer"
    assert todo["title"] == title, "Todo title does not match input"
    assert todo["isComplete"] is is_complete, "Todo isComplete does not match input"
    return todo


def _update_todo(token: str, todo_id: int, title: str, is_complete: bool) -> None:
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"id": todo_id, "title": title, "isComplete": is_complete},
        headers=headers,
    )
    assert resp.status_code == 200, f"Todo update failed: {resp.text}"


def _get_todo(token: str, todo_id: int) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert resp.status_code == 200, f"Get todo failed: {resp.text}"
    todo = resp.json()
    assert isinstance(todo, dict), "Get todo response is not a JSON object"
    return todo


def test_update_todo_correctly_changes_its_fields():
    # Arrange: unique user credentials
    email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPassword123!"

    # Register and obtain auth token
    _register_user(email, password)
    token = _login_user(email, password)

    # Create a todo
    original_title = "Initial Title"
    original_is_complete = False
    created = _create_todo(token, original_title, original_is_complete)
    todo_id = created["id"]

    # Act: update the todo
    new_title = "Updated Title"
    new_is_complete = True
    _update_todo(token, todo_id, new_title, new_is_complete)

    # Assert: retrieve and verify updated fields
    updated = _get_todo(token, todo_id)
    assert updated["id"] == todo_id, "Todo ID changed after update"
    assert updated["title"] == new_title, "Todo title was not updated correctly"
    assert updated["isComplete"] is new_is_complete, "Todo isComplete flag was not updated correctly"
