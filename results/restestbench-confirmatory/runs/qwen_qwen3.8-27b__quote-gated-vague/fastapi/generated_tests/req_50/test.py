import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_update_rejects_short_new_password():
    # Step 1: Register a new user
    register_payload = {
        "email": "testuser@example.com",
        "password": "validpassword123",
        "full_name": "Test User"
    }
    register_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=register_payload)
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # Step 2: Login to get access token
    login_data = {
        "username": "testuser@example.com",
        "password": "validpassword123"
    }
    login_resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=login_data)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]

    # Step 3: Attempt to update password with a 7-character new_password
    update_payload = {
        "current_password": "validpassword123",
        "new_password": "1234567"  # Exactly 7 characters
    }
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    update_resp = requests.patch(f"{BASE_URL}/api/v1/users/me/password", json=update_payload, headers=headers)

    # Assert that the request is rejected (422 Validation Error)
    assert update_resp.status_code == 422, f"Expected 422 for short password, got {update_resp.status_code}: {update_resp.text}"
