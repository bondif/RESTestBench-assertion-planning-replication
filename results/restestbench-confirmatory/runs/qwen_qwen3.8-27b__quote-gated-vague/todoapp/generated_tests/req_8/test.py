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

    # User1 creates a todo
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "User1's Todo"},
        headers={"Authorization": f"Bearer {token1}"},
    )
    assert create_resp.status_code == 201, f"Failed to create todo for user1: {create_resp.text}"
    todo_data = create_resp.json()
    todo_id = todo_data["id"]

    # User2 attempts to delete User1's todo
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token2}"},
    )

    # The requirement states: "Users cannot delete another user's todo"
    # The OpenAPI spec for DELETE /todos/{id} lists 404 as "Todo not found (or not owned by user)"
    # So we expect a 404 (or possibly 403, but spec says 404 for not owned)
    # The planned assertion is: "A user cannot delete a todo that belongs to another user."
    # This means the delete should NOT succeed (i.e., not 200).
    # Based on the spec, 404 is the expected response for "not owned by user".
    assert delete_resp.status_code != 200, "User2 was able to delete User1's todo, which should not be allowed"
    # More specifically, the spec indicates 404 for not owned
    assert delete_resp.status_code == 404, f"Expected 404 when deleting another user's todo, got {delete_resp.status_code}: {delete_resp.text}"
