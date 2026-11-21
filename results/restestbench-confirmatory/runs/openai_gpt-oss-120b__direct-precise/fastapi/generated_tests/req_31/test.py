import random
import string

import pytest
import requests


BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PASSWORD_URL = f"{BASE_URL}/api/v1/users/me/password"


def _random_password(length: int = 12) -> str:
    """Generate a random alphanumeric password of given length."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))


def test_update_password_with_incorrect_current_password():
    # 1. Authenticate as the built‑in admin user
    login_resp = requests.post(
        LOGIN_URL,
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
        timeout=5,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "Missing access_token in login response"
    token = login_json["access_token"]
    assert isinstance(token, str) and token, "access_token is not a non‑empty string"

    # 2. Prepare an incorrect password payload (current and new are the same random string)
    wrong_pwd = _random_password()
    payload = {
        "current_password": wrong_pwd,
        "new_password": wrong_pwd,
    }

    # 3. Attempt to change the password using the token
    headers = {"Authorization": f"Bearer {token}"}
    pwd_resp = requests.patch(
        UPDATE_PASSWORD_URL,
        json=payload,
        headers=headers,
        timeout=5,
    )

    # 4. Verify the API rejects the request with status 400 and the expected detail message
    assert pwd_resp.status_code == 400, f"Expected 400, got {pwd_resp.status_code}: {pwd_resp.text}"
    resp_json = pwd_resp.json()
    assert isinstance(resp_json, dict), "Password update response is not a JSON object"
    assert "detail" in resp_json, "Response JSON missing 'detail' key"
    assert resp_json["detail"] == "Incorrect password", (
        f"Unexpected detail message: {resp_json['detail']}"
    )
