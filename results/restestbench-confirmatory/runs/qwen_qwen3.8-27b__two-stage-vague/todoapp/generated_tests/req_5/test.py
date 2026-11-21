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
    # Login
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    data = login_resp.json()
    token = data["accessToken"]
    assert token, "No access token in login response"
    return token


def test_user_cannot_access_another_users_todo():
    """
    Test that a user cannot retrieve, update, or delete another user's todo.
    """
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
        json={"title": "User1's private todo", "isComplete": False},
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    todo_data = create_resp.json()
    todo_id = todo_data["id"]
    assert todo_id is not None, "No todo ID in creation response"

    # User2 tries to GET User1's todo
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token2}"},
    )
    # Should not be 200; expect 404 or 403
    assert get_resp.status_code != 200, "User2 was able to retrieve User1's todo"

    # User2 tries to PUT (update) User1's todo
    put_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"title": "Hacked title", "isComplete": True},
        headers={"Authorization": f"Bearer {token2}"},
    )
    # Should not be 200; expect 404, 403, or 400
    assert put_resp.status_code != 200, "User2 was able to update User1's todo"

    # User2 tries to DELETE User1's todo
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token2}"},
    )
    # Should not be 200; expect 404 or 403
    assert delete_resp.status_code != 200, "User2 was able to delete User1's todo"

    # Verify User1's todo still exists and is unchanged
    verify_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert verify_resp.status_code == 200, "User1's todo no longer accessible"
    verify_data = verify_resp.json()
    assert verify_data["title"] == "User1's private todo", "Todo title was modified"
    assert verify_data["isComplete"] is False, "Todo completion status was modified"
