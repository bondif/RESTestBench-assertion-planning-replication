import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_change_password_same_incorrect():
    # 1. Obtain an access token for the admin user
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Missing access_token in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Attempt to change password using the same incorrect string for both fields
    pwd_url = f"{BASE_URL}/api/v1/users/me/password"
    pwd_payload = {
        "current_password": "wrongpass123",
        "new_password": "wrongpass123",
    }
    pwd_resp = requests.patch(pwd_url, json=pwd_payload, headers=auth_headers)

    # 3. Verify that the request is rejected
    assert pwd_resp.status_code == 422, (
        f"Expected status 422 for invalid password change, got {pwd_resp.status_code}: {pwd_resp.text}"
    )
    resp_json = pwd_resp.json()
    assert isinstance(resp_json, dict), "Response is not a JSON object"
    assert "detail" in resp_json, "Response missing 'detail' field"
    assert isinstance(resp_json["detail"], list), "'detail' field is not a list"

    # 4. Ensure at least one validation error mentions the password issue
    error_messages = [err.get("msg", "").lower() for err in resp_json["detail"] if isinstance(err, dict)]
    assert any(
        "password" in msg for msg in error_messages
    ), f"No password-related validation error found in messages: {error_messages}"
