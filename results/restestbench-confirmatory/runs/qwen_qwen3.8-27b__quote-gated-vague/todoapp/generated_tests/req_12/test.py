import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def _register_and_login(email: str, password: str) -> str:
    """Register a user and return their access token."""
    # Register
    reg_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    # Registration may return 200 or 400 if already exists; we proceed to login regardless
    # Login
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, f"Login failed for {email}: {login_resp.text}"
    data = login_resp.json()
    token = data["accessToken"]
    return token


def test_user_cannot_update_another_users_todo():
    # Generate unique emails to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    user1_email = f"user1_{unique_id}@test.com"
    user2_email = f"user2_{unique_id}@test.com"
    password = "TestPass123!"

    # Register and login both users
    token1 = _register_and_login(user1_email, password)
    token2 = _register_and_login(user2_email, password)

    # User1 creates a todo
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "User1's Todo", "isComplete": False},
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert create_resp.status_code == 201, f"Failed to create todo for user1: {create_resp.text}"
    todo_data = create_resp.json()
    todo_id = todo_data["id"]

    # User2 attempts to update User1's todo
    update_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"id": todo_id, "title": "Hacked Title", "isComplete": True},
        headers={"Authorization": f"Bearer {token2}"},
    )

    # The requirement states: "Users cannot update another user's todo"
    # The API spec shows 404 for "Todo not found" which can include "not owned by user"
    # It also shows 400 for "ID mismatch"
    # We assert that the update is NOT successful (i.e., not 200)
    assert update_resp.status_code != 200, "User2 was able to update User1's todo, which should not be allowed"
