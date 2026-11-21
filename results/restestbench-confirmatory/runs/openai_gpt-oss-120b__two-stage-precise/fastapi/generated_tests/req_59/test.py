import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_invalid_user_uuid():
    # --- Step 1: obtain an access token as superuser ---
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, "Login should succeed"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Response must contain an access_token"
    access_token = login_json["access_token"]

    # --- Step 2: request a user with an invalid UUID ---
    invalid_user_url = f"{BASE_URL}/api/v1/users/not-a-uuid"
    headers = {"Authorization": f"Bearer {access_token}"}
    user_resp = requests.get(invalid_user_url, headers=headers)

    # --- Assertion: the server must reject the malformed UUID with 422 ---
    assert user_resp.status_code == 422, "Invalid UUID should trigger a 422 validation error"
