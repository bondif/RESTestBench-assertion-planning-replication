import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )


def _login_user(email: str, password: str) -> requests.Response:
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


def _delete_todo(token: str, todo_id: int) -> requests.Response:
    return requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def _get_todo(token: str, todo_id: int) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def test_cross_user_todo_deletion():
    # ----- Register two users -------------------------------------------------
    user_a_email = f"usera-{uuid.uuid4()}@example.com"
    user_b_email = f"userb-{uuid.uuid4()}@example.com"
    password = "Secret123!"

    # Register user A
    resp = _register_user(user_a_email, password)
    assert resp.status_code == 200  # Registering a new user returns 200 OK

    # Register user B
    resp = _register_user(user_b_email, password)
    assert resp.status_code == 200  # Registering a new user returns 200 OK

    # ----- Login both users ---------------------------------------------------
    resp = _login_user(user_a_email, password)
    assert resp.status_code == 200  # Login returns 200 OK
    token_a = resp.json().get("accessToken")
    assert token_a  # Login provides an access token

    resp = _login_user(user_b_email, password)
    assert resp.status_code == 200  # Login returns 200 OK
    token_b = resp.json().get("accessToken")
    assert token_b  # Login provides an access token

    # ----- User A creates a todo ---------------------------------------------
    resp = _create_todo(token_a, "User A's todo")
    assert resp.status_code == 201  # Creating a todo returns 201 Created
    todo = resp.json()
    todo_id = todo.get("id")
    assert isinstance(todo_id, int)  # Created TodoItem includes an id

    # ----- User B attempts to delete User A's todo ---------------------------
    resp = _delete_todo(token_b, todo_id)
    assert resp.status_code == 404  # Deleting a todo owned by another user returns 404

    # ----- User A verifies the todo still exists -----------------------------
    resp = _get_todo(token_a, todo_id)
    assert resp.status_code == 200  # Retrieving an existing todo returns 200 OK
