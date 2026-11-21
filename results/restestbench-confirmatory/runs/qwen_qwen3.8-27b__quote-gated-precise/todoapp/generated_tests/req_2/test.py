import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_create_todo_with_missing_title_returns_400():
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

    # Call POST /todos with missing title field
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    todo_payload = {
        "isComplete": False
    }
    todo_resp = requests.post(f"{BASE_URL}/todos", json=todo_payload, headers=headers)

    # Planned assertions
    assert todo_resp.status_code == 400, f"Expected status code 400, got {todo_resp.status_code}"
    
    response_body = todo_resp.text
    assert "The Title field is required." in response_body, f"Validation error message not found in response body: {response_body}"
