import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_delete_nonexistent_todo_returns_404():
    # Register a user
    register_payload = {
        "email": "testuser@example.com",
        "password": "password123"
    }
    register_resp = requests.post(f"{BASE_URL}/users/register", json=register_payload)
    assert register_resp.status_code == 200

    # Login to get access token
    login_payload = {
        "email": "testuser@example.com",
        "password": "password123"
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code == 200
    token = login_resp.json()["accessToken"]

    # Delete a non-existent todo (using a high ID that likely doesn't exist)
    headers = {"Authorization": f"Bearer {token}"}
    delete_resp = requests.delete(f"{BASE_URL}/todos/999999", headers=headers)
    
    # Assert the response status code is 404
    assert delete_resp.status_code == 404
