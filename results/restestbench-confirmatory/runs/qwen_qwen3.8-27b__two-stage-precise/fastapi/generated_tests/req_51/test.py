import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_update_too_long_returns_422():
    # Step 1: Register a new user
    signup_payload = {
        "email": "test51@example.com",
        "password": "oldpass123"
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, f"Signup failed with status {signup_resp.status_code}: {signup_resp.text}"

    # Step 2: Login to get token
    login_data = {
        "username": "test51@example.com",
        "password": "oldpass123"
    }
    login_resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=login_data)
    assert login_resp.status_code == 200, f"Login failed with status {login_resp.status_code}: {login_resp.text}"
    
    token_data = login_resp.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]

    # Step 3: Attempt to update password with a new password of 129 'a' characters
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_payload = {
        "current_password": "oldpass123",
        "new_password": "a" * 129
    }
    update_resp = requests.patch(f"{BASE_URL}/api/v1/users/me/password", json=update_payload, headers=headers)
    assert update_resp.status_code == 422, f"Expected 422 but got {update_resp.status_code}: {update_resp.text}"
