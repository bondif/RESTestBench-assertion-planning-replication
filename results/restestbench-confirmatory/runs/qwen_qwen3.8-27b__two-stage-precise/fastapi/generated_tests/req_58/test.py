import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_login_and_invalid_email_update():
    # Step 1: Register a new user
    signup_payload = {
        "email": "test58@example.com",
        "password": "validpass123"
    }
    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload
    )
    assert signup_response.status_code == 200

    # Step 2: Login to get token
    login_data = {
        "username": "test58@example.com",
        "password": "validpass123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200
    token_data = login_response.json()
    assert "access_token" in token_data
    access_token = token_data["access_token"]

    # Step 3: Attempt to update profile with invalid email
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_payload = {
        "email": "invalid@"
    }
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=headers
    )
    assert update_response.status_code == 422
