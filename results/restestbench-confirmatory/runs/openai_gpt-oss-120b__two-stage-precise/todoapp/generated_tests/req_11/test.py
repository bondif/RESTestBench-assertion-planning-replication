import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


@pytest.fixture(scope="function")
def registered_user():
    """Register a new user and return its credentials."""
    email = f"test-{uuid.uuid4()}@example.com"
    password = "TestPassword123!"
    user_info = {"email": email, "password": password}

    # Register
    reg_resp = requests.post(f"{BASE_URL}/users/register", json=user_info)
    assert reg_resp.status_code == 200, f"Register failed: {reg_resp.status_code}"

    return user_info


def test_update_nonexistent_todo_returns_404(registered_user):
    # Login
    login_resp = requests.post(f"{BASE_URL}/users/login", json=registered_user)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code}"
    token = login_resp.json().get("accessToken")
    assert token, "Login response missing accessToken"

    # Attempt to update a non‑existent todo
    todo_id = 99999
    update_url = f"{BASE_URL}/todos/{todo_id}"
    todo_body = {"id": todo_id, "title": "Test", "isComplete": False}
    headers = {"Authorization": f"Bearer {token}"}

    update_resp = requests.put(update_url, json=todo_body, headers=headers)
    assert update_resp.status_code == 404, (
        f"Expected 404 Not Found when updating non‑existent todo, got {update_resp.status_code}"
    )
