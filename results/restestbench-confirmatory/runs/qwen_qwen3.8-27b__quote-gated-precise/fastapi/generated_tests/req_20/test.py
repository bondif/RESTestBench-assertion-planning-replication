import requests
import pytest

BASE_URL = "http://localhost:8000"
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"


def test_superuser_me_profile():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 2: Retrieve the currently authenticated user's profile ("me" resource)
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"GET /users/me failed with status {me_response.status_code}: {me_response.text}"

    # Planned assertions:
    # 1. Verify the response body is present (non-empty).
    assert me_response.text is not None and len(me_response.text) > 0, "Response body is empty or None"

    # Parse JSON
    me_data = me_response.json()

    # 2. Verify the response JSON 'is_active' is True.
    assert me_data.get("is_active") is True, f"Expected 'is_active' to be True, got {me_data.get('is_active')}"

    # 3. Verify the response JSON 'is_superuser' is True.
    assert me_data.get("is_superuser") is True, f"Expected 'is_superuser' to be True, got {me_data.get('is_superuser')}"

    # 4. Verify the response JSON 'email' equals the configured first superuser.
    assert me_data.get("email") == SUPERUSER_EMAIL, f"Expected 'email' to be '{SUPERUSER_EMAIL}', got '{me_data.get('email')}'"
