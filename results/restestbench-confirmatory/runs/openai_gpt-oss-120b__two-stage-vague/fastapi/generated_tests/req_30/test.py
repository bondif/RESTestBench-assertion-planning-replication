import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_can_change_own_password_and_change_it_back():
    # 1. Obtain access token for the superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        # "grant_type": "password"  # optional, defaults to password flow
    }
    login_resp = requests.post(login_url, data=login_data)
    assert login_resp.status_code == 200, "Login should succeed with status 200"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Login response must contain an access_token"
    token = login_json["access_token"]
    auth_header = {"Authorization": f"Bearer {token}"}

    # 2. Change password to a new value
    change_pwd_url = f"{BASE_URL}/api/v1/users/me/password"
    new_password_payload = {
        "current_password": "password123",
        "new_password": "NewPass123!"
    }
    change_resp = requests.patch(change_pwd_url, json=new_password_payload, headers=auth_header)
    assert change_resp.status_code == 200, "Password change should succeed with status 200"

    # 3. Change password back to the original value
    revert_pwd_payload = {
        "current_password": "NewPass123!",
        "new_password": "password123"
    }
    revert_resp = requests.patch(change_pwd_url, json=revert_pwd_payload, headers=auth_header)
    assert revert_resp.status_code == 200, "Reverting password should succeed with status 200"
