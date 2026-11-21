import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_change_password_to_current():
    # Login as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Attempt to change password to the same current password
    update_password_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "current_password": "password123",
        "new_password": "password123"
    }
    
    response = requests.patch(update_password_url, headers=headers, json=payload)
    
    # The requirement states that a superuser cannot change their own password to the current password.
    # Therefore, the request should fail (not return 200).
    assert response.status_code != 200, "Superuser was able to change password to the current password, which should not be allowed."
