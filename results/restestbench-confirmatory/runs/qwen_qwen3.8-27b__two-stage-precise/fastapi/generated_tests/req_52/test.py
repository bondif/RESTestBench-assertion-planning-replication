import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_password_update_validation_error():
    # Step 1: Register a new user
    signup_payload = {
        "email": "test52@example.com",
        "password": "oldpass123"
    }
    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload
    )
    assert signup_response.status_code == 200, f"Signup failed with status {signup_response.status_code}: {signup_response.text}"

    # Step 2: Login to get token
    login_data = {
        "username": "test52@example.com",
        "password": "oldpass123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]

    # Step 3: Attempt to update password with invalid current_password (7 characters)
    update_password_payload = {
        "current_password": "1234567",  # 7 characters, should fail validation (min 8)
        "new_password": "newpass123"
    }
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=update_password_payload,
        headers=headers
    )
    assert update_response.status_code == 422, f"Expected 422 validation error, got {update_response.status_code}: {update_response.text}"
