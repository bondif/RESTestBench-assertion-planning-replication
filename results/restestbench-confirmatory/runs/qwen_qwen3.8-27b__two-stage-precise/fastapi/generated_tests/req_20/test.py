import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_me_profile():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 2: Retrieve the currently authenticated user's profile
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"GET /api/v1/users/me failed with status {me_response.status_code}: {me_response.text}"

    # Step 3: Verify the response body is present (non-empty)
    assert len(me_response.text) > 0, "Response body is empty"

    # Step 4: Parse JSON and verify fields
    me_data = me_response.json()
    
    # Verify 'is_active' is True
    assert me_data.get("is_active") is True, f"Expected 'is_active' to be True, got {me_data.get('is_active')}"
    
    # Verify 'is_superuser' is True
    assert me_data.get("is_superuser") is True, f"Expected 'is_superuser' to be True, got {me_data.get('is_superuser')}"
    
    # Verify 'email' equals the configured first superuser
    assert me_data.get("email") == "admin@example.com", f"Expected 'email' to be 'admin@example.com', got {me_data.get('email')}"
