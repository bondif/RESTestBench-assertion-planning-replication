import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_duplicate_admin_user_creation_rejected():
    # Login as admin to get an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Attempt to create a duplicate user with the same email as admin
    create_user_url = f"{BASE_URL}/api/v1/users/"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    user_payload = {
        "email": "admin@example.com",
        "password": "password123",
        "full_name": "Admin Duplicate",
        "is_active": True,
        "is_superuser": False,
    }
    create_response = requests.post(create_user_url, json=user_payload, headers=headers)

    # The creation should be rejected (not a success status)
    assert create_response.status_code != 200, "Duplicate user creation was not rejected"
