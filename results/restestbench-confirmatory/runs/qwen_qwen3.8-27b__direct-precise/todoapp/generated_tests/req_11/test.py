import pytest
import requests


def test_put_nonexistent_todo_returns_404():
    """
    Test that calling PUT /todos/99999 with a valid todo body returns 404 Not Found.
    Steps:
    1. Register a user
    2. Login to get access token
    3. Call PUT /todos/99999 with valid todo body
    4. Verify response status is 404
    """
    base_url = "http://localhost:5000"
    
    # Step 1: Register a user
    register_url = f"{base_url}/users/register"
    user_data = {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }
    
    register_response = requests.post(register_url, json=user_data)
    # Registration should succeed (200) or user might already exist, but we proceed to login
    # We don't strictly assert 200 here because the user might already be registered,
    # but the requirement says "Register a user and login", so we attempt both.
    
    # Step 2: Login to get access token
    login_url = f"{base_url}/users/login"
    login_response = requests.post(login_url, json=user_data)
    
    # Login should be successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response missing 'accessToken'"
    access_token = login_data["accessToken"]
    
    # Step 3: Call PUT /todos/99999 with valid todo body
    todo_url = f"{base_url}/todos/99999"
    todo_body = {
        "id": 99999,
        "title": "Test",
        "isComplete": False
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    put_response = requests.put(todo_url, json=todo_body, headers=headers)
    
    # Step 4: Verify response status is 404 Not Found
    assert put_response.status_code == 404, f"Expected 404 Not Found, but got {put_response.status_code}: {put_response.text}"
