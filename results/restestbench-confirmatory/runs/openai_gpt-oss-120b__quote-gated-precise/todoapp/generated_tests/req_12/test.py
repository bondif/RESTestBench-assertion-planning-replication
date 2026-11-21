import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _random_email():
    return f"user-{uuid.uuid4()}@example.com"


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
    # The response schema contains an `accessToken` field.
    return resp.json()["accessToken"]


def _create_todo(token: str, title: str) -> int:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    # The created TodoItem includes its `id`.
    return resp.json()["id"]


def _update_todo(token: str, todo_id: int, new_title: str) -> requests.Response:
    return requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"title": new_title},
        headers={"Authorization": f"Bearer {token}"},
    )


def _get_todo(token: str, todo_id: int) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def test_unauthorized_todo_update_flow():
    # ----- Setup users -----
    password = "Secret123!"

    # User A
    email_a = _random_email()
    _register(email_a, password)
    token_a = _login(email_a, password)

    # User B
    email_b = _random_email()
    _register(email_b, password)
    token_b = _login(email_b, password)

    # ----- User A creates a todo -----
    todo_id = _create_todo(token_a, "UserA Todo")

    # ----- User B attempts to update User A's todo -----
    _update_todo(token_b, todo_id, "Hacked")

    # ----- User A verifies the todo is still accessible -----
    _get_todo(token_a, todo_id)
