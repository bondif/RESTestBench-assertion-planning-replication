import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def _register(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict)
    assert "accessToken" in data and isinstance(data["accessToken"], str)
    return data["accessToken"]


def _create_todo(token: str, title: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, f"Create todo failed: {resp.text}"
    todo = resp.json()
    assert isinstance(todo, dict)
    assert "id" in todo and isinstance(todo["id"], int)
    assert todo.get("title") == title
    return todo


def _update_todo(token: str, todo_id: int, new_title: str) -> requests.Response:
    return requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"title": new_title},
        headers={"Authorization": f"Bearer {token}"},
    )


def _get_todo(token: str, todo_id: int) -> dict:
    resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, f"Get todo failed: {resp.text}"
    todo = resp.json()
    assert isinstance(todo, dict)
    return todo


def test_cross_user_todo_update_is_not_allowed():
    # ----- Arrange: create two distinct users -----
    user_a_email = f"usera-{uuid.uuid4()}@example.com"
    user_b_email = f"userb-{uuid.uuid4()}@example.com"
    password = "TestPassword123!"

    # Register both users
    reg_a = _register(user_a_email, password)
    assert reg_a.status_code == 200, f"UserA registration failed: {reg_a.text}"
    reg_b = _register(user_b_email, password)
    assert reg_b.status_code == 200, f"UserB registration failed: {reg_b.text}"

    # Login both users and obtain JWTs
    token_a = _login(user_a_email, password)
    token_b = _login(user_b_email, password)

    # UserA creates a todo
    todo_title_a = "UserA Todo"
    todo_a = _create_todo(token_a, todo_title_a)
    todo_id = todo_a["id"]

    # ----- Act: UserB attempts to update UserA's todo -----
    hack_resp = _update_todo(token_b, todo_id, "Hacked")

    # ----- Assert: Update should be rejected with 404 -----
    assert hack_resp.status_code == 404, f"Expected 404, got {hack_resp.status_code}: {hack_resp.text}"

    # ----- Verify: UserA's todo is unchanged -----
    fetched_todo = _get_todo(token_a, todo_id)
    assert fetched_todo["id"] == todo_id
    assert fetched_todo["title"] == todo_title_a
