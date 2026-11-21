import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Registration failed: {resp.text}"


def login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    # The spec defines tokenType and accessToken fields
    token_type = data.get("tokenType", "Bearer")
    access_token = data["accessToken"]
    return f"{token_type} {access_token}"


def create_todo(auth_header: str, title: str) -> int:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": auth_header},
    )
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo = resp.json()
    assert isinstance(todo, dict), "Todo response is not a JSON object"
    assert "id" in todo and isinstance(todo["id"], int), "Todo ID missing or not int"
    return todo["id"]


def delete_todo(auth_header: str, todo_id: int) -> requests.Response:
    return requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": auth_header},
    )


def test_user_cannot_delete_another_users_todo():
    # ----- Arrange ---------------------------------------------------------
    pwd = "Password123!"
    user1_email = f"user1_{uuid.uuid4().hex}@example.com"
    user2_email = f"user2_{uuid.uuid4().hex}@example.com"

    # Register both users
    register_user(user1_email, pwd)
    register_user(user2_email, pwd)

    # Login both users
    user1_auth = login_user(user1_email, pwd)
    user2_auth = login_user(user2_email, pwd)

    # User1 creates a todo
    todo_id = create_todo(user1_auth, "User1's private todo")

    # ----- Act -------------------------------------------------------------
    # User2 attempts to delete User1's todo
    delete_resp = delete_todo(user2_auth, todo_id)

    # ----- Assert ----------------------------------------------------------
    # According to the OpenAPI spec, deleting a todo not owned by the user
    # should return 404 (Todo not found (or not owned by user))
    assert delete_resp.status_code == 404, (
        f"Expected 404 when user2 deletes user1's todo, got {delete_resp.status_code}: "
        f"{delete_resp.text}"
    )

    # Ensure the todo still exists for user1
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": user1_auth},
    )
    assert get_resp.status_code == 200, (
        f"Todo should still be accessible by its owner after failed delete: "
        f"{get_resp.status_code} {get_resp.text}"
    )
