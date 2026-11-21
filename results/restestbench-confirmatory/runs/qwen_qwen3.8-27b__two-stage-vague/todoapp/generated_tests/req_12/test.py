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
    password = "SecurePass123!"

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
    # The OpenAPI spec for PUT /todos/{id} lists 404 as "Todo not found" which can imply not owned by user
    # It also lists 400 for "ID mismatch" but that's usually for body/path mismatch.
    # Typically, if a user tries to access a resource they don't own, the API returns 404 (to avoid leaking existence) or 403.
    # Given the spec says 404 is "Todo not found", and there is no 403 for PUT, we expect 404.
    # However, some implementations might return 400 or 403. Let's look at the spec again.
    # PUT /todos/{id} responses: 200, 400, 401, 404.
    # If the todo exists but belongs to another user, it's effectively "not found" for this user.
    # So we assert that the status code is NOT 200.
    # More specifically, it should be 404 based on common REST practices and the spec's 404 description.
    
    assert update_resp.status_code != 200, "User2 should not be able to update User1's todo"
    # To be more precise, we can assert it's 404 as per the spec's likely intent for unauthorized access to a resource
    assert update_resp.status_code == 404, f"Expected 404 when updating another user's todo, got {update_resp.status_code}: {update_resp.text}"
