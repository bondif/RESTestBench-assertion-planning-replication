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


def test_todo_ownership_and_isolation():
    # ----- Arrange -----------------------------------------------------------
    # generate unique user credentials
    user_a_email = f"usera_{uuid.uuid4()}@example.com"
    user_b_email = f"userb_{uuid.uuid4()}@example.com"
    password = "Password123!"

    # Register both users
    resp = _register(user_a_email, password)
    assert resp.status_code == 200, "UserA registration should succeed (200)"

    resp = _register(user_b_email, password)
    assert resp.status_code == 200, "UserB registration should succeed (200)"

    # Login both users and obtain bearer tokens
    resp = _login(user_a_email, password)
    assert resp.status_code == 200, "UserA login should succeed (200)"
    token_a = resp.json()["accessToken"]

    resp = _login(user_b_email, password)
    assert resp.status_code == 200, "UserB login should succeed (200)"
    token_b = resp.json()["accessToken"]

    # UserA creates a todo
    resp = _create_todo(token_a, "UserA Todo")
    assert resp.status_code == 201, "Todo creation should return 201"
    todo = resp.json()
    assert isinstance(todo.get("id"), int), "Created todo should contain an integer id"
    assert todo.get("title") == "UserA Todo", "Created todo should retain the supplied title"
    todo_id = todo["id"]

    # ----- Act ---------------------------------------------------------------
    # UserB attempts to update UserA's todo
    resp = _update_todo(token_b, todo_id, "Hacked")
    # Expected outcome per specification
    assert resp.status_code == 404, "Updating another user's todo should return 404"

    # UserA retrieves the todo to verify title unchanged
    resp = _get_todo(token_a, todo_id)
    assert resp.status_code == 200, "Owner should be able to retrieve the todo (200)"
    fetched = resp.json()
    assert fetched.get("title") == "UserA Todo", "Todo title must remain unchanged after unauthorized update"
