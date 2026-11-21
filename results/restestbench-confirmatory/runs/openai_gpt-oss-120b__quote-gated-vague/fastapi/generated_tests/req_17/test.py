import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_password_recovery_flow_new_user():
    # 1. Log in as superuser to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert login_resp.status_code == 200
    login_json = login_resp.json()
    # The token is required for subsequent authenticated calls
    assert "access_token" in login_json
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a new user (the one we will recover the password for)
    new_user_email = "newuser@example.com"
    create_user_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json={
            "email": new_user_email,
            "password": "StrongPass123!",
            "full_name": "New User",
        },
        headers=auth_headers,
    )
    assert create_user_resp.status_code == 200

    # 3. Trigger password recovery for the newly created user
    recover_resp = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{new_user_email}"
    )
    assert recover_resp.status_code == 200
