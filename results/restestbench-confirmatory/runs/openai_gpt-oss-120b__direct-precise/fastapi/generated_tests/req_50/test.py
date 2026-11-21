import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"
SIGNUP_URL = f"{BASE_URL}/api/v1/users/signup"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PWD_URL = f"{BASE_URL}/api/v1/users/me/password"
DELETE_ME_URL = f"{BASE_URL}/api/v1/users/me"


def test_update_password_validation_error():
    # ---------- 1. Register ----------
    email = "test50@example.com"
    password = "oldpass123"
    signup_payload = {
        "email": email,
        "password": password,
        # full_name is optional
    }
    signup_resp = requests.post(SIGNUP_URL, json=signup_payload, timeout=10)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert isinstance(signup_data, dict)
    assert signup_data.get("email") == email
    assert "id" in signup_data and isinstance(signup_data["id"], str)

    # ---------- 2. Login ----------
    login_payload = {
        "username": email,
        "password": password,
    }
    login_resp = requests.post(LOGIN_URL, data=login_payload, timeout=10)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert isinstance(login_data, dict)
    assert "access_token" in login_data and isinstance(login_data["access_token"], str)
    token = login_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ---------- 3. Attempt password update with too short new password ----------
    update_payload = {
        "current_password": password,
        "new_password": "1234567",  # 7 characters, below the 8‑char minimum
    }
    update_resp = requests.patch(
        UPDATE_PWD_URL, json=update_payload, headers=auth_headers, timeout=10
    )
    assert update_resp.status_code == 422, f"Expected 422, got {update_resp.status_code}"
    err_data = update_resp.json()
    assert isinstance(err_data, dict)
    assert "detail" in err_data and isinstance(err_data["detail"], list)
    # Ensure at least one validation error points to the new_password field
    loc_matches = [
        ".".join(str(part) for part in err.get("loc", []))
        for err in err_data["detail"]
    ]
    assert any("new_password" in loc for loc in loc_matches), "No validation error for new_password"

    # ---------- 4. Cleanup: delete the created user ----------
    delete_resp = requests.delete(DELETE_ME_URL, headers=auth_headers, timeout=10)
    assert delete_resp.status_code == 200, f"Cleanup delete failed: {delete_resp.text}"
