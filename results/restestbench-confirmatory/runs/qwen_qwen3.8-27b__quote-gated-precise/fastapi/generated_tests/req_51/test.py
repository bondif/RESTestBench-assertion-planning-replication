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
    # Structural precondition: signup should succeed to proceed
    assert signup_resp.status_code == 200, f"Signup failed with status {signup_resp.status_code}: {signup_resp.text}"

    # Step 2: Login to get token
    login_data = {
        "username": "test51@example.com",
        "password": "oldpass123"
    }
    login_resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=login_data)
    # Structural precondition: login should succeed to get token
    assert login_resp.status_code == 200, f"Login failed with status {login_resp.status_code}: {login_resp.text}"
    
    token_data = login_resp.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Attempt to update password with new_password of exactly 129 characters
    new_password = "a" * 129
    update_payload = {
        "current_password": "oldpass123",
        "new_password": new_password
    }
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_resp = requests.patch(f"{BASE_URL}/api/v1/users/me/password", json=update_payload, headers=headers)

    # Planned assertion: Verify the response status is 422 (validation error)
    assert update_resp.status_code == 422, f"Expected status 422, but got {update_resp.status_code}: {update_resp.text}"
