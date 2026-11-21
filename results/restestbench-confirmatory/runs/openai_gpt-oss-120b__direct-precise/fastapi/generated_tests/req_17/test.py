import re
import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _login(username: str, password: str) -> str:
    """Return access token for given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "access_token missing in login response"
    return data["access_token"]


def test_password_reset_flow():
    # ------------------------------------------------------------------
    # 1. Create a new user (no auth required on private endpoint)
    # ------------------------------------------------------------------
    user_email = f"testuser-{uuid.uuid4()}@example.com"
    initial_password = "InitialPass123!"
    new_password = "NewPass123!"
    create_payload = {
        "email": user_email,
        "password": initial_password,
        "full_name": "Test User",
        "is_verified": False,
    }
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=create_payload,
    )
    assert create_resp.status_code == 200, f"User creation failed: {create_resp.text}"
    user_data = create_resp.json()
    assert user_data.get("email") == user_email
    assert "id" in user_data

    # ------------------------------------------------------------------
    # 2. Authenticate as superuser
    # ------------------------------------------------------------------
    superuser_token = _login("admin@example.com", "password123")
    auth_headers = {"Authorization": f"Bearer {superuser_token}"}

    # ------------------------------------------------------------------
    # 3. Request password‑recovery HTML content for the new user
    # ------------------------------------------------------------------
    html_resp = requests.post(
        f"{BASE_URL}/api/v1/password-recovery-html-content/{user_email}",
        headers=auth_headers,
    )
    assert html_resp.status_code == 200, f"HTML content request failed: {html_resp.text}"
    html_content = html_resp.text
    # Expect a token somewhere in the HTML, e.g. ...?token=XYZ...
    token_match = re.search(r"token=([A-Za-z0-9\.\-_]+)", html_content)
    assert token_match, "Reset token not found in HTML content"
    reset_token = token_match.group(1)

    # ------------------------------------------------------------------
    # 4. Submit password reset request
    # ------------------------------------------------------------------
    reset_payload = {"token": reset_token, "new_password": new_password}
    reset_resp = requests.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json=reset_payload,
    )
    assert reset_resp.status_code == 200, f"Password reset failed: {reset_resp.text}"
    reset_json = reset_resp.json()
    assert reset_json == {"message": "Password updated successfully"}

    # ------------------------------------------------------------------
    # 5. Verify login with the new password succeeds
    # ------------------------------------------------------------------
    new_token = _login(user_email, new_password)
    assert new_token, "Login with new password did not return a token"
