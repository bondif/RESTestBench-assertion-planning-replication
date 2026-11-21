```python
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
    )
    assert resp.status_code == 200, f"Login failed for {username}"
    data = resp.json()
    assert "access_token" in data and isinstance(data["access_token"], str)
    return data["access_token"]


def _create_user(email: str, password: str, full_name: str = "Test User") -> dict:
    """Create a new user via public signup endpoint."""
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    assert resp.status_code == 200, "User creation failed"
    user = resp.json()
    # Verify required fields
    assert "email" in user and user["email"] == email
    assert "id" in user and isinstance(user["id"], str)
    # Ensure UUID format
    uuid.UUID(user["id"])
    return user


def _recover_password(email: str) -> dict:
    """Trigger password recovery for the given email."""
    resp = requests.post(f"{BASE_URL}/api/v1/password-recovery/{email}")
    assert resp.status_code == 200, "Password recovery request failed"
    msg = resp.json()
    assert "message" in msg and isinstance(msg["message"], str)
    return msg


def _get_recovery_html(email: str, admin_token: str) -> str:
    """Fetch the HTML content that contains the recovery token."""
    headers = {"Authorization": f"Bearer {admin_token}"}
    resp = requests.get(
        f"{BASE_URL}/api/v1/password-recovery-html-content/{email}", headers=headers
    )
    assert resp.status_code == 200, "Fetching recovery HTML failed"
    html = resp.text
    assert isinstance(html, str) and len(html) > 0
    return html


def _extract_token_from_html(html: str) -> str:
    """Extract the token parameter from the HTML content."""
    # Typical pattern: token=... (URL‑encoded or plain)
    match = re.search(r"token=([A-Za-z0-9\-\._]+)", html)
    assert match, "Recovery token not found in HTML"
    token = match.group(1)
    assert isinstance(token, str) and len(token) > 0
    return token


def _reset_password(token: str, new_password: str) -> dict:
    """Submit a new password using the recovery token."""
    payload = {"token": token, "new_password": new_password}
    resp = requests.post(f"{BASE_URL}/api/v1/reset-password/", json=payload)
    assert resp.status_code == 200, "Password reset failed"
    msg = resp.json()
    assert "message" in msg and isinstance(msg["message"], str)
    return msg


@pytest.mark.parametrize(
    "new_user_email,new_user_initial_password,new_user_new_password",
    [
        (
            f"testuser_{uuid.uuid4().hex[:8]}@example.com",
            "InitialPass1!",
            "NewPass2!",
        )
    ],
)
def test_password_recovery_flow(
    new_user_email: str,
    new_user
