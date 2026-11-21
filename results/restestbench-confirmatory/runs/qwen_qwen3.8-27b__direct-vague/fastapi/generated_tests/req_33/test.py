import pytest
import requests

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def test_superuser_cannot_change_password_to_current():
    """
    Verify that a superuser cannot change their own password to the same current password.
    """
    # Step 1: Login as superuser to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Attempt to change password to the same current password
    update_password_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "current_password": ADMIN_PASSWORD,
        "new_password": ADMIN_PASSWORD  # Same as current password
    }
    
    update_response = requests.patch(update_password_url, headers=headers, json=payload)
    
    # The API should reject this change
    # Expected behavior: 400 Bad Request or 422 Unprocessable Entity
    assert update_response.status_code in [400, 422], (
        f"Expected status code 400 or 422 when trying to set password to current password, "
        f"but got {update_response.status_code}: {update_response.text}"
    )
    
    # Verify the response contains an error message
    response_data = update_response.json()
    assert "detail" in response_data or "message" in response_data, (
        "Response should contain an error detail or message"
    )
    
    # Step 3: Verify the password was NOT changed by attempting to login with the old password
    # (It should still work since the password wasn't changed)
    verify_login_response = requests.post(login_url, data=login_data)
    assert verify_login_response.status_code == 200, (
        f"Login with original password failed after attempted password change. "
        f"Status: {verify_login_response.status_code}, Response: {verify_login_response.text}"
    )
