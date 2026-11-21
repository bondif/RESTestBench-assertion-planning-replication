import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_update_with_short_new_password_returns_422():
    # Step 1: Register a new user
    signup_payload = {
        "email": "test50@example.com",
        "password": "oldpass123"
    }
    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload
    )
    assert signup_response.status_code == 200, f"Signup failed with status {signup_response.status_code}: {signup_response.text}"

    # Step 2: Login to get token
    login_data = {
        "username": "test50@example.com",
        "password": "oldpass123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Attempt to update password with a 7-character new password
    update_password_payload = {
        "current_password": "oldpass123",
        "new_password": "1234567"  # Exactly 7 characters, which is less than the minimum of 8
    }
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=update_password_payload,
        headers=headers
    )

    # Step 4: Verify the response status is 422
    assert update_response.status_code == 422, f"Expected status 422, but got {update_response.status_code}: {update_response.text}"
