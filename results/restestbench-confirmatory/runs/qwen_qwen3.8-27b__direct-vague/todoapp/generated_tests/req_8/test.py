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


def create_todo(token, title):
    """Create a new todo for the authenticated user."""
    response = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title, "isComplete": False},
        headers={"Authorization": f"Bearer {token}"}
    )
    return response


def delete_todo(token, todo_id):
    """Delete a todo by ID for the authenticated user."""
    response = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    return response


def test_user_cannot_delete_another_users_todo():
    """
    Test that a user cannot delete another user's todo.
    
    Scenario:
    1. Register and login User A
    2. Register and login User B
    3. User A creates a todo
    4. User B attempts to delete User A's todo
    5. The deletion should fail (404 or 403)
    6. Verify that User A's todo still exists
    """
    # Generate unique email addresses to avoid conflicts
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
    assert "id" in todo_data, "Created todo should have an id"
    todo_id = todo_data["id"]
    assert todo_data["title"] == todo_title, "Todo title should match"
    
    # User B attempts to delete User A's todo
    delete_response = delete_todo(token_b, todo_id)
    
    # The deletion should fail - either 404 (not found) or 403 (forbidden)
    assert delete_response.status_code in [403, 404], \
        f"Expected 403 or 404 when deleting another user's todo, got {delete_response.status_code}: {delete_response.text}"
    
    # Verify that User A's todo still exists
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert get_response.status_code == 200, \
        f"User A's todo should still exist after failed deletion attempt, got {get_response.status_code}: {get_response.text}"
    
    # Verify the todo data is intact
    todo_after = get_response.json()
    assert todo_after["id"] == todo_id, "Todo ID should remain the same"
    assert todo_after["title"] == todo_title, "Todo title should remain the same"
