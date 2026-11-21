import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_delete_nonexistent_todo_returns_404():
    # Register a user
    user_data = {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }
    
    register_response = requests.post(f"{BASE_URL}/users/register", json=user_data)
    # We don't assert on register response status as per planned_assertions, but we need to proceed
    
    # Login to get access token
    login_response = requests.post(f"{BASE_URL}/users/login", json=user_data)
    
    # Extract access token from login response
    login_data = login_response.json()
    access_token = login_data.get("accessToken")
    
    # Call DELETE /todos/99999 with the access token
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(f"{BASE_URL}/todos/99999", headers=headers)
    
    # Assert the response status code is 404
    assert delete_response.status_code == 404
