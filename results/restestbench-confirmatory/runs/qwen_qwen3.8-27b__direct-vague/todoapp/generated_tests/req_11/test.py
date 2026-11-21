import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_update_nonexistent_todo_returns_404():
    """
    Test that updating a non-existent todo returns 404 Not Found.
    
    Steps:
    1. Register a new user
    2. Login to get access token
    3. Attempt to update a todo with a non-existent ID
    4. Assert that the response status code is 404
    """
    # Generate unique email to avoid conflicts
    unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPassword123!"
    
    # Step 1: Register a new user
    register_payload = {
        "email": unique_email,
        "password": password
    }
    
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload
    )
    
    # Registration should succeed (200)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Step 2: Login to get access token
    login_payload = {
        "email": unique_email,
        "password": password
    }
    
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    
    # Login should succeed (200)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Extract access token from response
    login_data = login_response.json()
    assert "accessToken" in login_data, f"Login response missing 'accessToken': {login_data}"
    access_token = login_data["accessToken"]
    
    # Step 3: Attempt to update a non-existent todo
    # Use a very large ID that is unlikely to exist
    non_existent_id = 999999999
    
    update_payload = {
        "id": non_existent_id,
        "title": "Updated Title",
        "isComplete": True
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.put(
        f"{BASE_URL}/todos/{non_existent_id}",
        json=update_payload,
        headers=headers
    )
    
    # Step 4: Assert that the response status code is 404
    assert update_response.status_code == 404, f"Expected 404 Not Found, but got {update_response.status_code}: {update_response.text}"
