import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    """Register a new user."""
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    # Registration should succeed (200 OK)
    assert resp.status_code == 200


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200
    data = resp.json()
    # The response schema defines an `accessToken` field
    assert "accessToken" in data
    return data["accessToken"]


def _create_todo(token: str, title: str) -> dict:
    """Create a new todo and return its representation."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers=headers,
    )
    # Creation should succeed (201 Created)
    assert resp.status_code == 201
    todo = resp.json()
    # The created todo must contain at least id, title and isComplete
    assert "id" in todo
    assert todo["title"] == title
    assert "isComplete" in todo
    return todo


def _get_todo_by_id(token: str, todo_id: int) -> dict:
    """Retrieve a todo by its ID."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert resp.status_code == 200
    return resp.json()


def test_get_todo_by_id_returns_correct_todo():
    """
    Scenario: Getting a specific todo by ID returns the correct todo.
    """
    # Arrange – create a unique user and obtain an auth token
    unique_email = f"user-{uuid.uuid4()}@example.com"
    password = "TestPassword123!"
    _register_user(unique_email, password)
    token = _login_user(unique_email, password)

    # Act – create a todo and then fetch it by ID
    created_todo = _create_todo(token, title="Sample Todo for GET")
    fetched_todo = _get_todo_by_id(token, created_todo["id"])

    # Assert – the fetched todo matches the one that was created
    assert fetched_todo["id"] == created_todo["id"]
    assert fetched_todo["title"] == created_todo["title"]
    assert fetched_todo["isComplete"] == created_todo["isComplete"]
