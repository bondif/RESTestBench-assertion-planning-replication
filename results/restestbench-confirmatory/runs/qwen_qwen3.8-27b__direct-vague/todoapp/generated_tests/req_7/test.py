import pytest
import requests


def test_delete_non_existent_todo_returns_failing_response():
    """
    Test that deleting a non-existent todo returns a failing response (404).
    
    Steps:
    1. Register a new user
    2. Login to get an access token
    3. Attempt to delete a todo with a non-existent ID
    4. Assert that the response is 404 (Not Found)
    """
    base_url = "http://localhost:5000"
    
    # Step 1: Register a new user
    register_url = f"{base_url}/users/register"
    user_data = {
        "email": "test_delete_nonexistent@example.com",
        "password": "TestPassword123!"
    }
    
    register_response = requests.post(register_url, json=user_data)
    
    # If user already exists, we can still proceed to login
    # The register endpoint might return 200 or 400 if already registered
    # We'll handle both cases by proceeding to login
    
    # Step 2: Login to get an access token
    login_url = f"{base_url}/users/login"
    login_response = requests.post(login_url, json=user_data)
    
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response missing 'accessToken'"
    access_token = login_data["accessToken"]
    
    # Step 3: Attempt to delete a non-existent todo
    # Use a very large ID that is unlikely to exist
    non_existent_id = 999999999
    delete_url = f"{base_url}/todos/{non_existent_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Step 4: Assert that the response is 404 (Not Found)
    assert delete_response.status_code == 404, f"Expected 404 for non-existent todo, but got {delete_response.status_code}: {delete_response.text}"
