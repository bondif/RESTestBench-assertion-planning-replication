import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_get_todos_without_auth_returns_401():
    """GET /todos without authentication should return 401 Unauthorized."""
    response = requests.get(f"{BASE_URL}/todos")
    assert response.status_code == 401


def test_post_todos_without_auth_returns_401():
    """POST /todos without authentication should return 401 Unauthorized."""
    payload = {"title": "Sample Todo"}
    response = requests.post(f"{BASE_URL}/todos", json=payload)
    assert response.status_code == 401


def test_get_todo_by_id_without_auth_returns_401():
    """GET /todos/{id} without authentication should return 401 Unauthorized."""
    # Using a placeholder ID; the actual value is irrelevant for the auth check.
    todo_id = 1
    response = requests.get(f"{BASE_URL}/todos/{todo_id}")
    assert response.status_code == 401


def test_put_todo_by_id_without_auth_returns_401():
    """PUT /todos/{id} without authentication should return 401 Unauthorized."""
    todo_id = 1
    payload = {"title": "Updated Title", "isComplete": True}
    response = requests.put(f"{BASE_URL}/todos/{todo_id}", json=payload)
    assert response.status_code == 401


def test_delete_todo_by_id_without_auth_returns_401():
    """DELETE /todos/{id} without authentication should return 401 Unauthorized."""
    todo_id = 1
    response = requests.delete(f"{BASE_URL}/todos/{todo_id}")
    assert response.status_code == 401
