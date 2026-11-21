import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_create_todo_without_title_returns_validation_error():
    # Register a user
    register_payload = {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }
    register_resp = requests.post(f"{BASE_URL}/users/register", json=register_payload)
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # Login to get access token
    login_payload = {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    
    login_data = login_resp.json()
    access_token = login_data.get("accessToken")
    assert access_token is not None, "Access token not found in login response"

    # Create a todo without a title
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    todo_payload = {
        "isComplete": False
    }
    create_resp = requests.post(f"{BASE_URL}/todos", json=todo_payload, headers=headers)
    
    # Assert that creating a todo without a title returns a validation error
    assert create_resp.status_code == 400, f"Expected 400 Bad Request, got {create_resp.status_code}: {create_resp.text}"
    
    # Verify the response contains validation error details
    response_data = create_resp.json()
    assert "errors" in response_data, "Validation error response should contain 'errors' field"
    assert "title" in response_data["errors"], "Validation errors should include 'title' field"
