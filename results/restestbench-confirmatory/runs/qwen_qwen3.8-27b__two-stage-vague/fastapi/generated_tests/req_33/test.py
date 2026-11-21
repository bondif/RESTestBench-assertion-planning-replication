import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_change_password_to_current():
    # Step 1: Obtain access token for superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, "Failed to obtain access token for superuser"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"

    # Step 2: Attempt to change password to the same value as current password
    update_password_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "current_password": "password123",
        "new_password": "password123",
    }
    update_response = requests.patch(update_password_url, headers=headers, json=payload)
    assert update_response.status_code >= 400, "Password change to same value should be rejected with non-2xx status"

    # Step 3: Verify error message indicates new password must be different
    response_body = update_response.json()
    # The error message should be in the 'detail' field
    detail = response_body.get("detail", "")
    assert "different" in detail.lower(), f"Error message should indicate new password must be different, got: {detail}"
