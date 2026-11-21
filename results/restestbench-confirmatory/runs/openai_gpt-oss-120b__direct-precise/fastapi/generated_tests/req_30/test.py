import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
PASSWORD_UPDATE_URL = f"{BASE_URL}/api/v1/users/me/password"


def _login(email: str, password: str) -> str:
    """Return access token for given credentials, asserting successful login."""
    resp = requests.post(
        LOGIN_URL,
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, f"Login failed with status {resp.status_code}"
    data = resp.json()
    assert isinstance(data, dict), "Login response is not a JSON object"
    assert "access_token" in data, "Missing access_token in login response"
    assert isinstance(data["access_token"], str), "access_token is not a string"
    return data["access_token"]


def _update_password(token: str, current_pw: str, new_pw: str):
    """Patch password endpoint and assert success."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": current_pw, "new_password": new_pw}
    resp = requests.patch(PASSWORD_UPDATE_URL, json=payload, headers=headers)
    assert resp.status_code == 200, f"Password update failed with status {resp.status_code}"
    data = resp.json()
    assert isinstance(data, dict), "Password update response is not a JSON object"
    assert "message" in data, "Missing 'message' in password update response"
    assert data["message"] == "Password updated successfully", (
        f"Unexpected message: {data['message']}"
    )


def test_superuser_password_update_flow():
    original_email = "admin@example.com"
    original_password = "password123"
    new_password = "NewPass123!"

    # 1. Login with original credentials
    original_token = _login(original_email, original_password)

    # 2. Update password to new password
    _update_password(original_token, original_password, new_password)

    # 3. Verify login works with the new password
    new_token = _login(original_email, new_password)

    # 4. Revert password back to original
    _update_password(new_token, new_password, original_password)

    # 5. Verify login works again with the original password
    _login(original_email, original_password)
