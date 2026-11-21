import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
CHANGE_PWD_URL = f"{BASE_URL}/api/v1/users/me/password"


def _login(username: str, password: str) -> str:
    """Return a bearer token for the given credentials."""
    resp = requests.post(
        LOGIN_URL,
        data={
            "username": username,
            "password": password,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Login response is not a JSON object"
    assert "access_token" in data, "Missing access_token in login response"
    assert isinstance(data["access_token"], str), "access_token is not a string"
    return data["access_token"]


def _change_password(token: str, current_pwd: str, new_pwd: str) -> None:
    """Change password using the provided token."""
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {"current_password": current_pwd, "new_password": new_pwd}
    resp = requests.patch(CHANGE_PWD_URL, json=payload, headers=headers)
    assert resp.status_code == 200, f"Password change failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Password change response is not a JSON object"
    assert "message" in data, "Missing 'message' in password change response"
    assert isinstance(data["message"], str), "'message' is not a string"


def test_superuser_can_change_own_password_and_revert():
    # Original credentials
    email = "admin@example.com"
    original_pwd = "password123"
    new_pwd = "NewPassw0rd!"

    # 1. Log in with original credentials
    token = _login(email, original_pwd)

    # 2. Change password to a new one
    _change_password(token, current_pwd=original_pwd, new_pwd=new_pwd)

    # 3. Verify login works with the new password
    new_token = _login(email, new_pwd)
    assert new_token != token, "New token should differ after password change"

    # 4. Change password back to the original password
    _change_password(new_token, current_pwd=new_pwd, new_pwd=original_pwd)

    # 5. Verify login works again with the original password
    final_token = _login(email, original_pwd)
    assert isinstance(final_token, str) and final_token, "Final login token is invalid"
