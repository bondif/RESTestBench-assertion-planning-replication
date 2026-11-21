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
    register_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"

    # Step 2: Login to get access token
    login_data = {
        "username": "testuser@example.com",
        "password": "validpassword123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 3: Attempt to update password with a 7-character new_password
    update_payload = {
        "current_password": "validpassword123",
        "new_password": "1234567"  # Exactly 7 characters
    }
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=update_payload,
        headers=headers
    )

    # Assert that the request is rejected with 422
    assert update_response.status_code == 422, f"Expected 422, got {update_response.status_code}: {update_response.text}"
