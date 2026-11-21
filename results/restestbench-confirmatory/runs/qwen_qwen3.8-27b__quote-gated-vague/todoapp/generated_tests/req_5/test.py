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
    assert token, "No access token returned"
    return token


def test_users_cannot_access_another_users_todo():
    """
    Test that users cannot access (GET, PUT, DELETE) another user's todo.
    """
    # Generate unique emails to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    user1_email = f"user1_{unique_id}@test.com"
    user2_email = f"user2_{unique_id}@test.com"
    password = "SecurePass123!"

    # Register and login both users
    token1 = _register_and_login(user1_email, password)
    token2 = _register_and_login(user2_email, password)

    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}

    # User1 creates a todo
    todo_title = f"Todo for user1_{unique_id}"
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": todo_title, "isComplete": False},
        headers=headers1,
    )
    assert create_resp.status_code == 201, f"Failed to create todo for user1: {create_resp.text}"
    todo_data = create_resp.json()
    todo_id = todo_data["id"]
    assert todo_id is not None, "Todo ID not returned"

    # User2 tries to GET user1's todo
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers2,
    )
    # Should not be 200; likely 404 or 403
    assert get_resp.status_code != 200, "User2 was able to retrieve User1's todo"

    # User2 tries to PUT (update) user1's todo
    put_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"title": "Hacked title", "isComplete": True},
        headers=headers2,
    )
    # Should not be 200; likely 404 or 403
    assert put_resp.status_code != 200, "User2 was able to update User1's todo"

    # User2 tries to DELETE user1's todo
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers2,
    )
    # Should not be 200; likely 404 or 403
    assert delete_resp.status_code != 200, "User2 was able to delete User1's todo"

    # Verify the todo still exists for User1
    verify_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers1,
    )
    assert verify_resp.status_code == 200, "User1's todo was deleted or inaccessible"
    verify_data = verify_resp.json()
    assert verify_data["title"] == todo_title, "User1's todo was modified by User2"
