import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_update_rejects_new_password_longer_than_128_chars():
    # Step 1: Register a new user
    email = "test_user_129@example.com"
    password = "validpass123"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User 129"
    }
    register_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=register_payload)
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # Step 2: Login to get access token
    login_payload = {
        "username": email,
        "password": password
    }
    login_resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    access_token = login_resp.json()["access_token"]

    # Step 3: Attempt to update password with a new_password of exactly 129 characters
    long_password = "a" * 129
    update_payload = {
        "current_password": password,
        "new_password": long_password
    }
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_resp = requests.patch(f"{BASE_URL}/api/v1/users/me/password", json=update_payload, headers=headers)

    # Assert that the endpoint rejects the request (422 Validation Error)
    assert update_resp.status_code == 422, f"Expected 422 for long password, got {update_resp.status_code}: {update_resp.text}"
