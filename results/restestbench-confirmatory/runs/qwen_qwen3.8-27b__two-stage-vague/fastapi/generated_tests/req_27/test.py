import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_normal_user_cannot_create_another_user():
    # Step 1: Register a normal (non-superuser) user
    register_payload = {
        "email": "normal_user@example.com",
        "password": "normalpass123",
        "full_name": "Normal User"
    }
    register_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=register_payload)
    assert register_resp.status_code == 200, f"Failed to register normal user: {register_resp.text}"

    # Step 2: Login as the normal user to get an access token
    login_payload = {
        "username": "normal_user@example.com",
        "password": "normalpass123"
    }
    login_resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=login_payload)
    assert login_resp.status_code == 200, f"Failed to login as normal user: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["access_token"]

    # Step 3: Attempt to create another user using the normal user's token
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    create_user_payload = {
        "email": "another_user@example.com",
        "password": "anotherpass123",
        "full_name": "Another User"
    }
    create_resp = requests.post(f"{BASE_URL}/api/v1/users/", json=create_user_payload, headers=headers)

    # Assert that the normal user cannot create another user
    # Typically, this should result in a 403 Forbidden or 401 Unauthorized
    assert create_resp.status_code in [401, 403], f"Expected 401 or 403, but got {create_resp.status_code}: {create_resp.text}"
