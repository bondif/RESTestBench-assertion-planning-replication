import pytest
import requests


def test_get_non_existent_todo_returns_404():
    """
    Test that getting a non-existent todo returns 404 Not Found.
    
    Steps:
    1. Register a new user
    2. Login to get access token
    3. Attempt to get a todo with a non-existent ID
    4. Assert that the response status code is 404
    """
    base_url = "http://localhost:5000"
    
    # Step 1: Register a new user
    register_url = f"{base_url}/users/register"
    user_data = {
        "email": "testuser404@example.com",
        "password": "TestPassword123!"
    }
    
    register_response = requests.post(register_url, json=user_data)
    # We expect either 200 (success) or 400 (if user already exists, which is fine for testing)
    assert register_response.status_code in [200, 400], f"Registration failed with status {register_response.status_code}"
    
    # Step 2: Login to get access token
    login_url = f"{base_url}/users/login"
    login_response = requests.post(login_url, json=user_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response does not contain accessToken"
    access_token = login_data["accessToken"]
    
    # Step 3: Attempt to get a todo with a non-existent ID
    # Use a very large ID that is unlikely to exist
    non_existent_id = 999999999
    get_todo_url = f"{base_url}/todos/{non_existent_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    get_response = requests.get(get_todo_url, headers=headers)
    
    # Step 4: Assert that the response status code is 404
    assert get_response.status_code == 404, f"Expected 404 Not Found, but got {get_response.status_code}"
