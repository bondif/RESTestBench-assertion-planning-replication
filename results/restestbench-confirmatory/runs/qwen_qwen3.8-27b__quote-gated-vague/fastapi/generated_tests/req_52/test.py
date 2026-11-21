import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_update_rejects_short_current_password():
    # First, register a user to get valid credentials
    register_payload = {
        "email": "testuser@example.com",
        "password": "validpassword123",
        "full_name": "Test User"
    }
    register_response = requests.post(f"{BASE_URL}/api/v1/users/signup", json=register_payload)
    
    # If user already exists, try to login instead
    if register_response.status_code == 400:
        login_payload = {
            "username": "testuser@example.com",
            "password": "validpassword123"
        }
        login_response = requests.post(
            f"{BASE_URL}/api/v1/login/access-token",
            data=login_payload
        )
        assert login_response.status_code == 200, f"Failed to login: {login_response.text}"
        token_data = login_response.json()
        access_token = token_data["access_token"]
    else:
        # If registration succeeded, login to get token
        login_payload = {
            "username": "testuser@example.com",
            "password": "validpassword123"
        }
        login_response = requests.post(
            f"{BASE_URL}/api/v1/login/access-token",
            data=login_payload
        )
        assert login_response.status_code == 200, f"Failed to login: {login_response.text}"
        token_data = login_response.json()
        access_token = token_data["access_token"]

    # Now attempt to update password with a 7-character current_password
    update_payload = {
        "current_password": "1234567",  # 7 characters, should be rejected
        "new_password": "newpassword123"
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=update_payload,
        headers=headers
    )
    
    # Assert that the response status code is 422
    assert response.status_code == 422, f"Expected 422 but got {response.status_code}: {response.text}"
