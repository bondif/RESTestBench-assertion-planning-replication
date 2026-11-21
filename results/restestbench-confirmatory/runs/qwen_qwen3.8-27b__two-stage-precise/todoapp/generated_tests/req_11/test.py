import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_register_login_and_put_nonexistent_todo():
    # Register a user
    user_info = {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }
    
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=user_info
    )
    
    # Assert registration was successful
    assert register_response.status_code == 200, f"Expected 200, got {register_response.status_code}"
    
    # Login with the registered user's credentials
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=user_info
    )
    
    # Assert login was successful and returns a valid access token
    assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, "Response does not contain 'accessToken'"
    access_token = login_data["accessToken"]
    assert access_token, "Access token is empty"
    
    # Call PUT /todos/99999 with a valid todo body and Bearer token
    todo_body = {
        "id": 99999,
        "title": "Test",
        "isComplete": False
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    put_response = requests.put(
        f"{BASE_URL}/todos/99999",
        json=todo_body,
        headers=headers
    )
    
    # Assert the response status is 404 Not Found
    assert put_response.status_code == 404, f"Expected 404, got {put_response.status_code}"
