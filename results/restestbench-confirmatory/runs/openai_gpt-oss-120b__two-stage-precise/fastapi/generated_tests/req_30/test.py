import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login(email: str, password: str) -> dict:
    """Helper to obtain an access token."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    # Structural precondition: the response must contain a JSON body with an access token.
    json_data = resp.json()
    assert "access_token" in json_data
    return json_data


def _update_password(token: str, current_password: str, new_password: str) -> dict:
    """Helper to call the password‑update endpoint."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": current_password, "new_password": new_password}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password", json=payload, headers=headers
    )
    # Structural precondition: the response must contain a JSON body with a message field.
    json_data = resp.json()
    assert "message" in json_data
    return json_data


def test_superuser_password_update_flow():
    """Exercise the full password‑change cycle for the superuser."""
    original_email = "admin@example.com"
    original_password = "password123"

    # 1. Log in with original credentials.
    login_resp = _login(original_email, original_password)
    original_token = login_resp["access_token"]

    # 2. Generate a new password (must be at least 8 characters).
    new_password = f"NewPass-{uuid.uuid4().hex[:12]}"

    # 3. Update the password using the superuser token.
    update_resp = _update_password(original_token, original_password, new_password)
    # No value assertion on the message – only structural check performed in helper.

    # 4. Verify that login with the new password succeeds.
    new_login_resp = _login(original_email, new_password)
    new_token = new_login_resp["access_token"]
    assert new_token != original_token  # token should change after password update

    # 5. Revert the password back to the original.
    revert_resp = _update_password(new_token, new_password, original_password)

    # 6. Verify that login with the original password succeeds again.
    final_login_resp = _login(original_email, original_password)
    final_token = final_login_resp["access_token"]
    assert final_token != new_token  # token should change after reverting password
