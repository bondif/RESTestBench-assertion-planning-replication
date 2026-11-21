import pytest
import requests
import uuid


def test_get_nonexistent_todo_returns_404():
    """
    Test that GET /todos/99999 returns 404 Not Found after registering and logging in.
    """
    base_url = "http://localhost:5000"
    
    # Generate unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"
    
    # Step 1: Register a user
    register_url = f"{base_url}/users/register"
    register_payload = {
        "email": email,
        "password": password
    }
    
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Step 2: Login to get access token
    login_url = f"{base_url}/users/login"
    login_payload = {
        "email": email,
        "password": password
    }
    
    login_response = requests.post(login_url, json=login_payload)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Verify login response structure
    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response missing 'accessToken'"
    assert "tokenType" in login_data, "Login response missing 'tokenType'"
    assert login_data["tokenType"] == "Bearer", f"Expected tokenType 'Bearer', got '{login_data['tokenType']}'"
    
    access_token = login_data["accessToken"]
    assert access_token, "Access token should not be empty"
    
    # Step 3: Call GET /todos/99999 with the access token
    todo_url = f"{base_url}/todos/99999"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    todo_response = requests.get(todo_url, headers=headers)
    
    # Verify the response status code is 404
    assert todo_response.status_code == 404, f"Expected status code 404, got {todo_response.status_code}: {todo_response.text}"
