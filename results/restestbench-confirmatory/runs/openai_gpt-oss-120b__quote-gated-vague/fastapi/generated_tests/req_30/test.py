import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login(username: str, password: str) -> str:
    """Return an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    assert resp.status_code == 200, "login should succeed"
    token = resp.json().get("access_token")
    assert token, "access token must be present"
    return token


def _change_password(token: str, current_password: str, new_password: str) -> None:
    """Change the password of the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "current_password": current_password,
        "new_password": new_password,
    }
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password", json=payload, headers=headers
    )
    # The superuser can change their own password (and later change it back)
    assert resp.status_code == 200, "password change should succeed"


def test_superuser_can_change_own_password_and_change_it_back():
    # Superuser credentials as stated in the requirement
    username = "admin@example.com"
    original_password = "password123"
    temporary_password = "TempPass123"

    # 1. Log in with original credentials
    token = _login(username, original_password)

    # 2. Change password to a temporary one
    _change_password(token, current_password=original_password, new_password=temporary_password)

    # 3. Verify we can log in with the new password
    new_token = _login(username, temporary_password)

    # 4. Change password back to the original
    _change_password(
        new_token, current_password=temporary_password, new_password=original_password
    )

    # 5. Verify we can log in again with the original password
    final_token = _login(username, original_password)
    # final_token existence already asserted in _login
