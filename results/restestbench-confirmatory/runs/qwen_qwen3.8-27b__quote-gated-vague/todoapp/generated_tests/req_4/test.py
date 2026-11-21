import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_get_non_existent_todo_returns_404():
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

    # Get a non-existent todo by ID (using a large ID that is unlikely to exist)
    non_existent_id = 999999
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    resp = requests.get(f"{BASE_URL}/todos/{non_existent_id}", headers=headers)
    
    # Planned assertion: A GET request to a non-existent todo ID returns a 404 status code.
    assert resp.status_code == 404, f"Expected 404 for non-existent todo, but got {resp.status_code}"
