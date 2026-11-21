import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_delete_nonexistent_todo_returns_failing_response():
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
    
    token_data = login_resp.json()
    access_token = token_data.get("accessToken")
    assert access_token is not None, "Access token not found in login response"

    # Attempt to delete a non-existent todo (using a high ID unlikely to exist)
    non_existent_id = 999999
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_resp = requests.delete(f"{BASE_URL}/todos/{non_existent_id}", headers=headers)

    # Assert that the response is failing (not a success status)
    assert delete_resp.status_code >= 400, f"Expected a failing response, but got {delete_resp.status_code}"
