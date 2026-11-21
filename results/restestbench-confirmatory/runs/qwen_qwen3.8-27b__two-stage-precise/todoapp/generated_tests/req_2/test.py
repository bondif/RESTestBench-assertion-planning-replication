import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_post_todos_missing_title_returns_400_with_validation_error():
    # Register a user
    user_payload = {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }
    register_resp = requests.post(f"{BASE_URL}/users/register", json=user_payload)
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # Login to get access token
    login_resp = requests.post(f"{BASE_URL}/users/login", json=user_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data.get("accessToken")
    assert access_token is not None, "Access token not found in login response"

    # Call POST /todos with missing title field
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    todo_payload = {
        "isComplete": False
    }
    todos_resp = requests.post(f"{BASE_URL}/todos", json=todo_payload, headers=headers)

    # Assert status code is 400
    assert todos_resp.status_code == 400, f"Expected 400, got {todos_resp.status_code}"

    # Assert response body contains validation error indicating 'The Title field is required.'
    response_body = todos_resp.text
    assert "The Title field is required." in response_body, (
        f"Expected validation error 'The Title field is required.' in response body, got: {response_body}"
    )
