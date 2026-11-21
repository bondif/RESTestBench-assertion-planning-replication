import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_update_nonexistent_todo_returns_404():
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

    # Send PUT request to a non-existent todo ID
    non_existent_id = 999999
    update_payload = {
        "title": "Updated Title",
        "isComplete": False
    }
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    resp = requests.put(
        f"{BASE_URL}/todos/{non_existent_id}",
        json=update_payload,
        headers=headers
    )

    # Assert that the response status code is 404
    assert resp.status_code == 404
