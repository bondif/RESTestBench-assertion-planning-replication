import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login(email: str, password: str) -> str:
    """Return an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    # Structural precondition: the response must contain an access token.
    token = resp.json().get("access_token")
    assert token, "login response does not contain an access_token"
    return token


def _update_password(token: str, current: str, new: str) -> None:
    """Update the password of the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": current, "new_password": new}
    requests.patch(f"{BASE_URL}/api/v1/users/me/password", json=payload, headers=headers)


@pytest.mark.parametrize("original_password", ["password123"])
def test_superuser_password_cycle(original_password: str):
    """
    1. Log in as the superuser and obtain a token.
    2. Change the superuser's password to a newly generated one.
    3. Verify that the new password can be used to log in.
    4. Revert the password back to the original.
    5. Verify that the original password works again.
    """
    # 1. Initial login
    token = _login("admin@example.com", original_password)

    # 2. Change password to a new random value
    new_password = f"TmpPass-{uuid.uuid4().hex[:12]}"
    _update_password(token, current=original_password, new=new_password)

    # 3. Log in with the new password
    new_token = _login("admin@example.com", new_password)

    # 4. Revert password back to the original
    _update_password(new_token, current=new_password, new=original_password)

    # 5. Log in again with the original password to confirm revert
    _login("admin@example.com", original_password)
