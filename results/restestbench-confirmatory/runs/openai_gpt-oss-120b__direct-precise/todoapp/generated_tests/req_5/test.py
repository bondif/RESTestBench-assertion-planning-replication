import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=10,
    )


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=10,
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Login response is not a JSON object"
    assert "accessToken" in data, "accessToken missing in login response"
    token = data["accessToken"]
    assert isinstance(token, str) and token, "accessToken is not a non‑empty string"
    return token


def _create_todo(token: str, title: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo = resp.json()
    assert isinstance(todo, dict), "Todo creation response is not a JSON object"
    assert "id" in todo and isinstance(todo["id"], int), "Todo ID missing or not integer"
    assert todo.get("title") == title, "Todo title does not match"
    return todo


def _get_todo(token: str, todo_id: int) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )


def test_todo_access_isolation():
    # Unique test credentials
    password = "Password123!"
    email_a = f"userA-{uuid.uuid4()}@example.com"
    email_b = f"userB-{uuid.uuid4()}@example.com"

    # Register both users
    reg_a = _register_user(email_a, password)
    assert reg_a.status_code == 200, f"UserA registration failed: {reg_a.text}"
    reg_b = _register_user(email_b, password)
    assert reg_b.status_code == 200, f"UserB registration failed: {reg_b.text}"

    # Login both users and obtain JWTs
    token_a = _login_user(email_a, password)
    token_b = _login_user(email_b, password)

    # UserA creates a todo
    todo = _create_todo(token_a, "UserA's secret todo")
    todo_id = todo["id"]

    # UserB attempts to retrieve UserA's todo
    resp = _get_todo(token_b, todo_id)
    assert resp.status_code == 404, (
        f"Expected 404 when UserB accesses UserA's todo, got {resp.status_code}: {resp.text}"
    )
