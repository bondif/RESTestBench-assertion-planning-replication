import pytest
import requests

BASE_URL = "http://localhost:8000"


def login(username: str, password: str) -> str:
    """Obtain an access token for the given user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": username,
            "password": password,
            "scope": "",
        },
    )
    assert resp.status_code == 200, "login should succeed"
    token = resp.json().get("access_token")
    assert token, "access token must be present in login response"
    return token


def delete_own_user(token: str) -> requests.Response:
    """Attempt to delete the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/users/me", headers=headers)


def test_superuser_cannot_delete_own_account():
    """
    Verify that a superuser cannot delete their own account.
    The test assumes a superuser with known credentials exists.
    """
    # ---- Arrange ---------------------------------------------------------
    # Replace these credentials with the actual superuser credentials in the test environment.
    superuser_email = "admin@example.com"
    superuser_password = "admin"

    # ---- Act -------------------------------------------------------------
    token = login(superuser_email, superuser_password)
    delete_resp = delete_own_user(token)

    # ---- Assert ----------------------------------------------------------
    # The API must not allow a superuser to delete themselves.
    # According to the specification a successful delete returns 200,
    # therefore any non‑200 status indicates the operation is blocked.
    assert delete_resp.status_code != 200, (
        f"Expected superuser deletion to be blocked, got status {delete_resp.status_code}"
    )
