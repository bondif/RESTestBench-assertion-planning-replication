import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_put_nonexistent_todo_returns_404():
    # Register a user
    user_data = {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }
    register_resp = requests.post(f"{BASE_URL}/users/register", json=user_data)
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.status_code}"

    # Login to get access token
    login_resp = requests.post(f"{BASE_URL}/users/login", json=user_data)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code}"
    
    login_data = login_resp.json()
    access_token = login_data.get("accessToken")
    assert access_token is not None, "Access token not found in login response"

    # Prepare headers with Bearer token
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Prepare todo body
    todo_body = {
        "id": 99999,
        "title": "Test",
        "isComplete": False
    }

    # Call PUT /todos/99999
    put_resp = requests.put(f"{BASE_URL}/todos/99999", json=todo_body, headers=headers)

    # Assert the response status is 404
    assert put_resp.status_code == 404, f"Expected 404, got {put_resp.status_code}"
