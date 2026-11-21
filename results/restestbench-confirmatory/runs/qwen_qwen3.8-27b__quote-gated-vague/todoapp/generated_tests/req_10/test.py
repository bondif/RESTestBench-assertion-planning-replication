import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_update_todo_with_mismatched_id_returns_400():
    # Register a user
    register_payload = {
        "email": "mismatch_test_user@example.com",
        "password": "SecurePass123!"
    }
    register_resp = requests.post(f"{BASE_URL}/users/register", json=register_payload)
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.status_code}"

    # Login to get token
    login_payload = {
        "email": "mismatch_test_user@example.com",
        "password": "SecurePass123!"
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code}"
    token = login_resp.json()["accessToken"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create a todo
    create_payload = {
        "title": "Test Todo for Mismatch",
        "isComplete": False
    }
    create_resp = requests.post(f"{BASE_URL}/todos", json=create_payload, headers=headers)
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.status_code}"
    created_todo = create_resp.json()
    actual_id = created_todo["id"]

    # Attempt to update with a mismatched ID in the body
    # The path ID is actual_id, but the body ID is different (e.g., actual_id + 1)
    mismatched_id = actual_id + 1
    update_payload = {
        "id": mismatched_id,
        "title": "Updated Title",
        "isComplete": False
    }
    update_resp = requests.put(
        f"{BASE_URL}/todos/{actual_id}",
        json=update_payload,
        headers=headers
    )

    # Assert the specific planned behavior
    assert update_resp.status_code == 400, f"Expected 400 Bad Request for mismatched ID, got {update_resp.status_code}"
