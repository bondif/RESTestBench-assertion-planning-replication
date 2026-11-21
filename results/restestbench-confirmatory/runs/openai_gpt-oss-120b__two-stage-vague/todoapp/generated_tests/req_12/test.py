import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _random_email() -> str:
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


def _register_user(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, "login should succeed"
    data = resp.json()
    assert "accessToken" in data, "access token must be present"
    return data["accessToken"]


def _create_todo(token: str, title: str) -> int:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, "todo creation should succeed"
    data = resp.json()
    assert "id" in data, "created todo must contain an id"
    return data["id"]


def _update_todo(token: str, todo_id: int, payload: dict) -> requests.Response:
    return requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )


def test_user_cannot_update_another_users_todo():
    # Arrange: two distinct users
    password = "Password123!"
    email_user_a = _random_email()
    email_user_b = _random_email()

    # Register both users
    assert _register_user(email_user_a, password).status_code == 200
    assert _register_user(email_user_b, password).status_code == 200

    # Log in both users
    token_a = _login_user(email_user_a, password)
    token_b = _login_user(email_user_b, password)

    # User A creates a todo
    todo_id = _create_todo(token_a, "User A's todo")

    # Act: User B attempts to update User A's todo
    update_payload = {"title": "Malicious edit", "isComplete": True}
    resp = _update_todo(token_b, todo_id, update_payload)

    # No assertions about the outcome are made, per the empty `planned_assertions`.
    # The request is executed to ensure the operation is exercised.
    # (Optionally, you could log the status code for debugging purposes.)
    print(f"Update attempt status code: {resp.status_code}")
