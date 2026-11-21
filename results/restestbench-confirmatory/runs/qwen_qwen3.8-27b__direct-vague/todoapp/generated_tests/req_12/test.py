import pytest
import requests
import uuid

BASE_URL = "http://localhost:5000"


def register_user(email, password):
    """Register a new user and return the response."""
    response = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password}
    )
    return response


def login_user(email, password):
    """Login a user and return the access token."""
    response = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password}
    )
    if response.status_code == 200:
        data = response.json()
        return data.get("accessToken")
    return None


def create_todo(token, title, is_complete=False):
    """Create a new todo for the authenticated user."""
    response = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title, "isComplete": is_complete},
        headers={"Authorization": f"Bearer {token}"}
    )
    return response


def update_todo(token, todo_id, title, is_complete=False):
    """Update a todo by ID for the authenticated user."""
    response = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"id": todo_id, "title": title, "isComplete": is_complete},
        headers={"Authorization": f"Bearer {token}"}
    )
    return response


def test_user_cannot_update_another_users_todo():
    """
    Test that a user cannot update another user's todo.
    
    Scenario:
    1. Register and login User A
    2. Register and login User B
    3. User A creates a todo
    4. User B attempts to update User A's todo
    5. The update should fail (404 or 403)
    """
    # Generate unique email addresses for test users
    unique_id = str(uuid.uuid4())
    user_a_email = f"user_a_{unique_id}@test.com"
    user_b_email = f"user_b_{unique_id}@test.com"
    password = "TestPassword123!"

    # Register User A
    response_a = register_user(user_a_email, password)
    assert response_a.status_code == 200, f"User A registration failed: {response_a.text}"

    # Register User B
    response_b = register_user(user_b_email, password)
    assert response_b.status_code == 200, f"User B registration failed: {response_b.text}"

    # Login User A
    token_a = login_user(user_a_email, password)
    assert token_a is not None, "User A login failed"

    # Login User B
    token_b = login_user(user_b_email, password)
    assert token_b is not None, "User B login failed"

    # User A creates a todo
    todo_title = f"Todo for User A {unique_id}"
    create_response = create_todo(token_a, todo_title)
    assert create_response.status_code == 201, f"Todo creation failed: {create_response.text}"
    
    todo_data = create_response.json()
    todo_id = todo_data.get("id")
    assert todo_id is not None, "Todo ID not found in response"
    assert todo_data.get("title") == todo_title, "Todo title mismatch"

    # User B attempts to update User A's todo
    update_response = update_todo(token_b, todo_id, "Updated by User B")
    
    # The update should fail - either 404 (not found) or 403 (forbidden)
    assert update_response.status_code in [403, 404], \
        f"Expected 403 or 404 when User B tries to update User A's todo, but got {update_response.status_code}: {update_response.text}"

    # Verify that User A's todo was not modified
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert get_response.status_code == 200, f"Failed to get User A's todo: {get_response.text}"
    
    todo_after = get_response.json()
    assert todo_after.get("title") == todo_title, \
        f"Todo was modified by another user. Expected '{todo_title}', got '{todo_after.get('title')}'"
