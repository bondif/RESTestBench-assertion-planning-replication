import pytest
import requests

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def test_superuser_retrieves_own_profile():
    # Step 1: Login as superuser to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD,
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 2: Retrieve own profile using the access token
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Failed to retrieve profile: {me_response.text}"
    profile = me_response.json()

    # Assertions based on planned_assertions
    # 1. The returned profile is the active superuser
    assert profile.get("is_active") is True, "Profile is not active"
    assert profile.get("is_superuser") is True, "Profile is not a superuser"

    # 2. The returned profile has the configured email
    assert profile.get("email") == ADMIN_EMAIL, f"Email mismatch: expected {ADMIN_EMAIL}, got {profile.get('email')}"
