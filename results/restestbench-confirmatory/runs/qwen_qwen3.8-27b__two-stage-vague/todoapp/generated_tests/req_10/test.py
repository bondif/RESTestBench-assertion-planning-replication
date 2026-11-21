import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_update_todo_with_mismatched_id_returns_400():
    # Register a user
    email = "mismatch_test_user@example.com"
    password = "TestPassword123!"
    reg_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert reg_resp.status_code == 200, f"Registration failed: {reg_resp.text}"

    # Login to get token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["accessToken"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create a todo
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Test Todo for Mismatch"},
        headers=headers,
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    created_todo = create_resp.json()
    actual_id = created_todo["id"]

    # Attempt to update with a mismatched ID in the body
    mismatched_id = actual_id + 999999
    update_resp = requests.put(
        f"{BASE_URL}/todos/{actual_id}",
        json={"id": mismatched_id, "title": "Updated Title"},
        headers=headers,
    )

    # Assert the planned behavior: 400 Bad Request on ID mismatch
    assert update_resp.status_code == 400, (
        f"Expected 400 Bad Request for mismatched ID, got {update_resp.status_code}: {update_resp.text}"
    )
