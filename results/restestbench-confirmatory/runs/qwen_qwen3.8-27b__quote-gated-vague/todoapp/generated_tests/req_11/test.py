import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_update_nonexistent_todo_returns_404():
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

    # Attempt to update a non-existent todo (using a high ID unlikely to exist)
    non_existent_id = 999999
    update_payload = {
        "id": non_existent_id,
        "title": "Updated Title",
        "isComplete": False
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    update_resp = requests.put(
        f"{BASE_URL}/todos/{non_existent_id}",
        json=update_payload,
        headers=headers
    )
    
    # Planned assertion: Updating a non-existent todo returns a 404 status code.
    assert update_resp.status_code == 404, f"Expected 404, got {update_resp.status_code}: {update_resp.text}"
