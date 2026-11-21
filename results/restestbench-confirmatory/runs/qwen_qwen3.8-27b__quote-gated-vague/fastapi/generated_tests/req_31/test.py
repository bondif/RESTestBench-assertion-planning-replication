import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_password_change_rejected_with_same_incorrect_password():
    # Step 1: Login as admin to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Attempt to change password with same incorrect string for current and new password
    # The requirement says "same incorrect string for current and new password"
    # We'll use a string that is definitely not the current password (password123)
    # and use the same string for both current_password and new_password
    incorrect_password = "wrongpassword123"
    
    password_change_url = f"{BASE_URL}/api/v1/users/me/password"
    password_change_data = {
        "current_password": incorrect_password,
        "new_password": incorrect_password
    }
    
    change_response = requests.patch(password_change_url, json=password_change_data, headers=headers)
    
    # The requirement states that this attempt should be rejected
    # Rejection typically means a non-2xx status code (like 400, 401, 403, 422, etc.)
    assert change_response.status_code >= 400, f"Expected rejection (status >= 400), but got {change_response.status_code}"
