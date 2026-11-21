import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_can_change_and_revert_password():
    # Step 1: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "access_token missing in login response"
    access_token = token_data["access_token"]
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Change password to a new one
    change_password_url = f"{BASE_URL}/api/v1/users/me/password"
    new_password = "newpassword456"
    change_password_data = {
        "current_password": "password123",
        "new_password": new_password
    }
    change_response = requests.patch(change_password_url, json=change_password_data, headers=headers)
    assert change_response.status_code == 200, f"Expected 200, got {change_response.status_code}: {change_response.text}"
    
    # Step 3: Re-authenticate with the new password to verify it was changed
    login_data_new = {
        "username": "admin@example.com",
        "password": new_password
    }
    login_response_new = requests.post(login_url, data=login_data_new)
    assert login_response_new.status_code == 200, f"Expected 200, got {login_response_new.status_code}: {login_response_new.text}"
    
    token_data_new = login_response_new.json()
    assert "access_token" in token_data_new, "access_token missing in new login response"
    access_token_new = token_data_new["access_token"]
    
    headers_new = {
        "Authorization": f"Bearer {access_token_new}",
        "Content-Type": "application/json"
    }
    
    # Step 4: Change password back to the original
    revert_password_data = {
        "current_password": new_password,
        "new_password": "password123"
    }
    revert_response = requests.patch(change_password_url, json=revert_password_data, headers=headers_new)
    assert revert_response.status_code == 200, f"Expected 200, got {revert_response.status_code}: {revert_response.text}"
    
    # Step 5: Verify the original password works again
    login_data_original = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response_original = requests.post(login_url, data=login_data_original)
    assert login_response_original.status_code == 200, f"Expected 200, got {login_response_original.status_code}: {login_response_original.text}"
