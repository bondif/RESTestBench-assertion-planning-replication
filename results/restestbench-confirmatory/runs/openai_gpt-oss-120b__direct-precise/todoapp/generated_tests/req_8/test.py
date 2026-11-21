```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Register failed ({resp.status_code}): {resp.text}"


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed ({resp.status_code}): {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Login response is not JSON object"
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
    assert resp.status_code == 201, f"Create todo failed ({resp.status_code}): {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Create todo response is not JSON object"
    assert "id" in data and isinstance(data["id"], int), "Todo id missing or not int"
    assert data.get("title") == title, "Created todo title mismatch"
    return data["id"]


def _get_todo(token: str, todo_id: int) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)


def _delete_todo(token: str, todo_id: int) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/todos/{todo_id}", headers=headers)


def test_todo_access_control():
    # ---------- Arrange ----------
    password = "TestPass123!"
    email_a = f"usera-{uuid.uuid4()}@example.com"
    email_b = f"userb-{uuid.uuid4()}@example.com"

    # Register both users
    _register_user(email_a, password)
    _register_user(email_b, password)

    # Login both users
    token_a = _login_user(email_a, password)
    token_b = _login_user(email_b, password)

    # UserA creates a todo
    todo_title = "UserA's secret todo"
    todo_id = _create_todo(token_a, todo_title)

    # ---------- Act ----------
    # UserB attempts to delete UserA's todo
    delete_resp = _delete_todo(token_b, todo_id)

    # ---------- Assert ----------
    # Deleting another user's
