import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )


def _login(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )


def _create_todo(token: str, title: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )


def _update_todo(token: str, todo_id: int, title: str) -> requests.Response:
    return requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )


def _get_todo(token: str, todo_id: int) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def test_user_cannot_update_another_users_todo():
    # ----- Arrange -----------------------------------------------------------
    user1_email = f"user1_{uuid.uuid4().hex}@example.com"
    user2_email = f"user2_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # Register both users
    resp = _register(user1_email, password)
    assert resp.status_code == 200, f"User1 registration failed: {resp.text}"
    resp = _register(user2_email, password)
    assert resp.status_code == 200, f"User2 registration failed: {resp.text}"

    # Login both users
    resp = _login(user1_email, password)
    assert resp.status_code == 200, f"User1 login failed: {resp.text}"
    token1 = resp.json().get("accessToken")
    assert isinstance(token1, str) and token1, "User1 token missing or not a string"

    resp = _login(user2_email, password)
    assert resp.status_code == 200, f"User2 login failed: {resp.text}"
    token2 = resp.json().get("accessToken")
    assert isinstance(token2, str) and token2, "User2 token missing or not a string"

    # User1 creates a todo
    todo_title = "User1's original todo"
    resp = _create_todo(token1, todo_title)
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo_data = resp.json()
    assert isinstance(todo_data, dict), "Todo creation response is not a JSON object"
    assert "id" in todo_data and isinstance(todo_data["id"], int), "Todo ID missing or not int"
    assert todo_data.get("title") == todo_title, "Created todo title mismatch"
    todo_id = todo_data["id"]

    # ----- Act ---------------------------------------------------------------
    # User2 attempts to update User1's todo
    malicious_title = "Hacked title"
    resp = _update_todo(token2, todo_id, malicious_title)

    # ----- Assert ------------------------------------------------------------
    # Expecting 404 (not found / not owned) according to API spec
    assert resp.status_code == 404, f"Expected 404 when updating another user's todo, got {resp.status_code}: {resp.text}"

    # Verify the original todo is unchanged for User1
    resp = _get_todo(token1, todo_id)
    assert resp.status_code == 200, f"Fetching original todo failed: {resp.text}"
    fetched = resp.json()
    assert fetched.get("title") == todo_title, "Todo title was altered by unauthorized update"
