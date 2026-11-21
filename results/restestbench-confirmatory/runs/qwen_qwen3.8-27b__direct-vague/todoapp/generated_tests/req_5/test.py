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
    """Create a new todo item and return the response."""
    response = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title, "isComplete": False},
        headers={"Authorization": f"Bearer {token}"}
    )
    return response


def get_todo_by_id(token, todo_id):
    """Get a specific todo by ID."""
    response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    return response


def update_todo(token, todo_id, title, is_complete=False):
    """Update a todo item."""
    response = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"id": todo_id, "title": title, "isComplete": is_complete},
        headers={"Authorization": f"Bearer {token}"}
    )
    return response


def delete_todo(token, todo_id):
    """Delete a todo item."""
    response = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    return response


def test_user_cannot_access_another_users_todo():
    """
    Test that a user cannot access another user's todo items.
    
    Scenario:
    1. Register and login two different users (User A and User B)
    2. User A creates a todo item
    3. User B attempts to access User A's todo item by ID
    4. Verify that User B receives a 404 (Not Found) or 403 (Forbidden) response
    5. Verify that User B cannot update or delete User A's todo item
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
    
    # User A creates a todo item
    todo_title = f"User A's Private Todo {unique_id}"
    create_response = create_todo(token_a, todo_title)
    assert create_response.status_code == 201, f"Todo creation failed: {create_response.text}"
    
    todo_data = create_response.json()
    assert "id" in todo_data, "Created todo should have an ID"
    todo_id = todo_data["id"]
    assert todo_data["title"] == todo_title, "Todo title should match"
    
    # User B attempts to GET User A's todo by ID
    get_response = get_todo_by_id(token_b, todo_id)
    # The API should return 404 (Not Found) or 403 (Forbidden) to prevent access
    assert get_response.status_code in [403, 404], \
        f"User B should not be able to access User A's todo. Expected 403 or 404, got {get_response.status_code}"
    
    # User B attempts to UPDATE User A's todo
    update_response = update_todo(token_b, todo_id, "Hacked Title", is_complete=True)
    # The API should return 404 (Not Found) or 403 (Forbidden) to prevent update
    assert update_response.status_code in [403, 404], \
        f"User B should not be able to update User A's todo. Expected 403 or 404, got {update_response.status_code}"
    
    # User B attempts to DELETE User A's todo
    delete_response = delete_todo(token_b, todo_id)
    # The API should return 404 (Not Found) or 403 (Forbidden) to prevent deletion
    assert delete_response.status_code in [403, 404], \
        f"User B should not be able to delete User A's todo. Expected 403 or 404, got {delete_response.status_code}"
    
    # Verify that User A's todo still exists and is unchanged
    verify_response = get_todo_by_id(token_a, todo_id)
    assert verify_response.status_code == 200, f"User A should still be able to access their own todo: {verify_response.text}"
    
    verify_data = verify_response.json()
    assert verify_data["id"] == todo_id, "Todo ID should remain unchanged"
    assert verify_data["title"] == todo_title, "Todo title should remain unchanged"
    assert verify_data["isComplete"] == False, "Todo completion status should remain unchanged"
    
    # Cleanup: Delete User A's todo
    cleanup_response = delete_todo(token_a, todo_id)
    assert cleanup_response.status_code == 200, f"Cleanup deletion failed: {cleanup_response.text}"
