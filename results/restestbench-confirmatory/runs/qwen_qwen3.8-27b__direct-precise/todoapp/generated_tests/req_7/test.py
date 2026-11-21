import pytest
import requests
import uuid


def test_delete_nonexistent_todo_returns_404():
    """
    Test that deleting a non-existent todo (ID 99999) returns 404 Not Found.
    Steps:
    1. Register a new user
    2. Login to get an access token
    3. Call DELETE /todos/99999 with the access token
    4. Verify the response status code is 404
    """
    base_url = "http://localhost:5000"
    
    # Generate unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"
    
    # Step 1: Register a new user
    register_url = f"{base_url}/users/register"
    register_payload = {
        "email": email,
        "password": password
    }
    
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Step 2: Login to get an access token
    login_url = f"{base_url}/users/login"
    login_payload = {
        "email": email,
        "password": password
    }
    
    login_response = requests.post(login_url, json=login_payload)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Verify login response structure
    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response missing 'accessToken' field"
    assert "tokenType" in login_data, "Login response missing 'tokenType' field"
    
    access_token = login_data["accessToken"]
    assert access_token is not None and isinstance(access_token, str), "Access token should be a non-empty string"
    
    # Step 3: Call DELETE /todos/99999 with the access token
    delete_url = f"{base_url}/todos/99999"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Step 4: Verify the response status code is 404
    assert delete_response.status_code == 404, f"Expected 404 Not Found, but got {delete_response.status_code}: {delete_response.text}"
