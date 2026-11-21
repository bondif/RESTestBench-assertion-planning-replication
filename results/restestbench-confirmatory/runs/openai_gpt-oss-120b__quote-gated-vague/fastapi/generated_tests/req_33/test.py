import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
CHANGE_PWD_URL = f"{BASE_URL}/api/v1/users/me/password"

SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"


def get_access_token():
    """Obtain an OAuth2 access token for the superuser."""
    payload = {
        "grant_type": "password",
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
        "scope": "",
    }
    resp = requests.post(LOGIN_URL, data=payload)
    # Assertion: a superuser exists and can log in successfully
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    json_body = resp.json()
    assert "access_token" in json_body, "Login response missing access_token"
    return json_body["access_token"]


def test_superuser_cannot_change_password_to_current():
    """
    Verify that a superuser cannot change their own password to the current password.
    """
    token = get_access_token()
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "current_password": SUPERUSER_PASSWORD,
        "new_password": SUPERUSER_PASSWORD,  # same as current
    }

    resp = requests.patch(CHANGE_PWD_URL, json=payload, headers=headers)

    # Assertion: changing to the current password is not allowed
    assert resp.status_code == 422, (
        "Expected validation error (422) when attempting to set password "
        f"to the current value, got {resp.status_code}"
    )
