import pytest
import requests
import secrets
import string

BASE_URL = "http://localhost:8000"


def _random_password(length: int = 12) -> str:
    """Generate a random alphanumeric password of the given length."""
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def test_admin_change_password_incorrect():
    # 1. Sign in with the built‑in admin account to obtain an access token.
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200  # structural precondition
    token = login_resp.json().get("access_token")
    assert token  # ensure we received a token

    # 2. Attempt to change the password with an incorrect current password.
    change_pwd_url = f"{BASE_URL}/api/v1/users/me/password"
    wrong_pwd = _random_password()
    change_payload = {
        "current_password": wrong_pwd,
        "new_password": wrong_pwd,
    }
    headers = {"Authorization": f"Bearer {token}"}
    change_resp = requests.patch(change_pwd_url, json=change_payload, headers=headers)

    # 3. Verify the response status is 400.
    assert change_resp.status_code == 400

    # 4. Verify the response body contains the expected detail message.
    resp_json = change_resp.json()
    assert resp_json.get("detail") == "Incorrect password"
