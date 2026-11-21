import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User"):
    """Helper to create a user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    # The signup endpoint should succeed (200). If it does not, the test cannot continue.
    assert resp.status_code == 200, f"User registration failed: {resp.status_code}"
    return resp.json()


def test_login_rejects_wrong_password():
    """
    Verify that the login endpoint does not grant an access token when the password is incorrect.
    """
    # Arrange: create a unique user
    email = f"user-{uuid.uuid4()}@example.com"
    correct_password = "CorrectPass123!"
    wrong_password = "WrongPass123!"
    _register_user(email=email, password=correct_password)

    # Act: attempt to obtain a token with the wrong password
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": wrong_password,
            # grant_type defaults to "password" per the schema; omit to use default handling
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )

    # Assert: login should be rejected (i.e., not a successful 200 response)
    assert login_resp.status_code != 200, (
        f"Expected login to fail with wrong password, but got status {login_resp.status_code}"
    )

    # Additionally, ensure that no access token is present in the response body
    try:
        body = login_resp.json()
    except ValueError:
        body = {}
    assert "access_token" not in body, "Response should not contain an access token for wrong password"
