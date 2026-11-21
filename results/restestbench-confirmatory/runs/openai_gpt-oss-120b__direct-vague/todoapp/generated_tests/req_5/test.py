import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )


def login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed for {email}"
    data = resp.json()
    assert "accessToken" in data, "accessToken missing in login response"
    return data["accessToken"]


def create_todo(token: str, title: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, "Todo creation failed"
    todo = resp.json()
    # Verify required fields and types
    assert isinstance(todo, dict)
    assert "id" in todo and isinstance(todo["id"], int)
    assert todo["title"] == title
    assert "isComplete" in todo and isinstance(todo["isComplete"], bool)
    return todo


def get_todo(token: str, todo_id: int) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def list_todos(token: str) -> list:
    resp = requests.get(
        f"{BASE_URL}/todos",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, "Listing todos failed"
    todos = resp.json()
    assert isinstance(todos, list)
    return todos


def test_user_cannot_access_another_users_todo():
    # ----- Arrange: create two distinct users -----
    user_a_email = f"usera_{uuid.uuid4().hex}@example.com"
    user_b_email = f"userb_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"

    # Register both users
    assert register_user(user_a_email, password).status_code == 200
    assert register_user(user_b_email, password).status_code == 200

    # Login both users
    token_a = login_user(user_a_email, password)
    token_b = login_user(user_b_email, password)

    # User A creates a todo
    todo_title = "User A's secret todo"
    todo = create_todo(token_a, todo_title)
    todo_id = todo["id"]

    # ----- Act & Assert: User B must NOT be able to access User A's todo -----
    # 1. GET by ID should return 404 (not found / not owned)
    resp_get = get_todo(token_b, todo_id)
    assert resp_get.status_code == 404, (
        f"User B was able to GET todo {todo_id} owned by User A"
    )

    # 2. DELETE by ID should also return 404 (not found / not owned)
    resp_del = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert resp_del.status_code == 404, (
        f"User B was able to DELETE todo {todo_id} owned by User A"
    )

    # 3. List todos for User B must NOT contain User A's todo ID
    todos_b = list_todos(token_b)
    ids_b = {item["id"] for item in todos_b if "id" in item}
    assert todo_id not in ids_b, "User B's todo list contains User A's todo"

    # ----- Cleanup (optional) -----
    # Ensure User A can still access their own todo
    resp_get_a = get_todo(token_a, todo_id)
    assert resp_get_a.status_code == 200
    fetched = resp_get_a.json()
    assert fetched["id"] == todo_id
    assert fetched["title"] == todo_title
