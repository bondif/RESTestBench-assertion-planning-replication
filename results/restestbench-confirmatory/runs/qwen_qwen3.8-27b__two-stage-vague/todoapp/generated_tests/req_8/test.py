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


def test_user_cannot_delete_another_users_todo():
    # Generate unique emails to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    user1_email = f"user1_{unique_id}@test.com"
    user2_email = f"user2_{unique_id}@test.com"
    password = "TestPass123!"

    # Register and login both users
    token1 = _register_and_login(user1_email, password)
    token2 = _register_and_login(user2_email, password)

    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}

    # User1 creates a todo
    todo_title = f"Todo for user1 {unique_id}"
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": todo_title, "isComplete": False},
        headers=headers1,
    )
    assert create_resp.status_code == 201, f"Failed to create todo for user1: {create_resp.text}"
    todo_data = create_resp.json()
    todo_id = todo_data["id"]

    # User2 attempts to delete User1's todo
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers2,
    )

    # Assertion 1: API should return 404
    assert delete_resp.status_code == 404, (
        f"Expected 404 when user2 tries to delete user1's todo, "
        f"but got {delete_resp.status_code}: {delete_resp.text}"
    )

    # Assertion 2: The todo should still be accessible by the original owner (user1)
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers1,
    )
    assert get_resp.status_code == 200, (
        f"Expected todo to still exist for user1, but got {get_resp.status_code}: {get_resp.text}"
    )
    fetched_todo = get_resp.json()
    assert fetched_todo["id"] == todo_id, "Fetched todo ID does not match original"
    assert fetched_todo["title"] == todo_title, "Fetched todo title does not match original"
