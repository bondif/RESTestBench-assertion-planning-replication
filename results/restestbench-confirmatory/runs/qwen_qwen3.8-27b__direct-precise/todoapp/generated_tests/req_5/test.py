import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def generate_email(prefix: str) -> str:
    """Generate a unique email address for testing."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}@test.com"


def test_user_b_cannot_access_user_a_todo():
    """
    Test that UserB cannot access UserA's todo and receives 404 Not Found.
    
    Scenario:
    1. Register two users (userA and userB)
    2. Login with each user
    3. UserA creates a todo and notes the returned ID
    4. UserB calls GET /todos/{id} using userA's todo ID
    5. Verify the response status is 404 Not Found
    """
    # Generate unique credentials for both users
    user_a_email = generate_email("userA")
    user_a_password = "SecurePass123!"
    
    user_b_email = generate_email("userB")
    user_b_password = "SecurePass456!"
    
    # Step 1: Register UserA
    register_a_response = requests.post(
        f"{BASE_URL}/users/register",
        json={
            "email": user_a_email,
            "password": user_a_password
        }
    )
    assert register_a_response.status_code == 200, f"UserA registration failed: {register_a_response.text}"
    
    # Step 2: Register UserB
    register_b_response = requests.post(
        f"{BASE_URL}/users/register",
        json={
            "email": user_b_email,
            "password": user_b_password
        }
    )
    assert register_b_response.status_code == 200, f"UserB registration failed: {register_b_response.text}"
    
    # Step 3: Login as UserA
    login_a_response = requests.post(
        f"{BASE_URL}/users/login",
        json={
            "email": user_a_email,
            "password": user_a_password
        }
    )
    assert login_a_response.status_code == 200, f"UserA login failed: {login_a_response.text}"
    
    login_a_data = login_a_response.json()
    assert "accessToken" in login_a_data, "UserA login response missing accessToken"
    user_a_token = login_a_data["accessToken"]
    assert isinstance(user_a_token, str) and len(user_a_token) > 0, "UserA access token is invalid"
    
    # Step 4: Login as UserB
    login_b_response = requests.post(
        f"{BASE_URL}/users/login",
        json={
            "email": user_b_email,
            "password": user_b_password
        }
    )
    assert login_b_response.status_code == 200, f"UserB login failed: {login_b_response.text}"
    
    login_b_data = login_b_response.json()
    assert "accessToken" in login_b_data, "UserB login response missing accessToken"
    user_b_token = login_b_data["accessToken"]
    assert isinstance(user_b_token, str) and len(user_b_token) > 0, "UserB access token is invalid"
    
    # Step 5: UserA creates a todo
    todo_title = f"Test Todo {uuid.uuid4().hex[:6]}"
    create_todo_response = requests.post(
        f"{BASE_URL}/todos",
        json={
            "title": todo_title,
            "isComplete": False
        },
        headers={
            "Authorization": f"Bearer {user_a_token}",
            "Content-Type": "application/json"
        }
    )
    assert create_todo_response.status_code == 201, f"Todo creation failed: {create_todo_response.text}"
    
    todo_data = create_todo_response.json()
    assert "id" in todo_data, "Created todo response missing id"
    todo_id = todo_data["id"]
    assert isinstance(todo_id, int), f"Todo ID should be an integer, got {type(todo_id)}"
    assert todo_id > 0, "Todo ID should be positive"
    assert todo_data.get("title") == todo_title, "Created todo title does not match"
    
    # Step 6: UserB tries to access UserA's todo
    get_todo_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={
            "Authorization": f"Bearer {user_b_token}"
        }
    )
    
    # Step 7: Verify the response is 404 Not Found
    assert get_todo_response.status_code == 404, (
        f"Expected 404 Not Found when UserB accesses UserA's todo, "
        f"but got {get_todo_response.status_code}. Response: {get_todo_response.text}"
    )
