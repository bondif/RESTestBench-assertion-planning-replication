import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    # Registration should succeed
    assert resp.status_code == 200, f"Registration failed: {resp.text}"


def login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    # Access token is required for authenticated calls
    assert "accessToken" in data, "accessToken missing in login response"
    return data["accessToken"]


def create_todo(token: str, title: str) -> int:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo = resp.json()
    assert "id" in todo, "Created todo does not contain an id"
    return todo["id"]


def update_todo(token: str, todo_id: int, new_title: str) -> requests.Response:
    return requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"title": new_title},
        headers={"Authorization": f"Bearer {token}"},
    )


def random_email() -> str:
    return f"user-{uuid.uuid4()}@example.com"


def random_password() -> str:
    return f"Pass-{uuid.uuid4()}"


def test_user_cannot_update_another_users_todo():
    # Arrange: create two distinct users
    email_a = random_email()
    password_a = random_password()
    register_user(email_a, password_a)
    token_a = login_user(email_a, password_a)

    email_b = random_email()
    password_b = random_password()
    register_user(email_b, password_b)
    token_b = login_user(email_b, password_b)

    # User A creates a todo
    todo_id = create_todo(token_a, "User A's todo")

    # Act: User B attempts to update User A's todo
    resp = update_todo(token_b, todo_id, "Malicious update")

    # Assert: the update must not succeed (cannot update another user's todo)
    assert resp.status_code != 200, (
        f"Unexpected success: User B was able to update User A's todo (status {resp.status_code})"
    )
