import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> dict:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic


def _login(username: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": username,
            "password": password,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    resp.raise_for_status()
    token_data = resp.json()
    return token_data["access_token"]


@pytest.mark.parametrize(
    "current_password,new_password",
    [
        ("shortpw", "newpassword123"),  # 7‑char current_password (invalid)
    ],
)
def test_update_password_validation_error(current_password: str, new_password: str):
    """
    Password update should reject a current_password shorter than the required minimum (8 chars)
    and respond with HTTP 422.
    """
    # 1. Register a fresh user
    email = f"user-{uuid.uuid4()}@example.com"
    original_password = "ValidPass123"  # meets the 8‑char minimum
    _register_user(email=email, password=original_password)

    # 2. Log in to obtain a JWT token
    token = _login(username=email, password=original_password)

    # 3. Attempt to update the password with an invalid current_password length
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {"current_password": current_password, "new_password": new_password}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password", json=payload, headers=headers
    )

    # 4. Verify that the API returns a validation error (422)
    assert resp.status_code == 422
