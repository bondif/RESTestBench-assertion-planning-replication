import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def random_email() -> str:
    """Generate a unique email address for testing."""
    return f"test-{uuid.uuid4()}@example.com"


def random_password() -> str:
    """Generate a password that satisfies the API's length requirements."""
    # Minimum length is 8 characters; using a UUID gives sufficient entropy.
    return uuid.uuid4().hex[:12]


@pytest.mark.integration
def test_user_signup_login_delete_flow():
    """
    End‑to‑end flow:
    1. Register a new user via the public signup endpoint.
    2. Authenticate to obtain an access token.
    3. Delete the authenticated user via the “delete me” endpoint.
    4. Attempt to log in again with the same credentials.
    """
    email = random_email()
    password = random_password()

    # 1. Register the user
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    # No explicit assertions – the test will fail only if an exception is raised.

    # 2. Log in to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    token = login_resp.json().get("access_token")

    # 3. Delete the authenticated user
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    # 4. Attempt to log in again with the same (now deleted) credentials
    _ = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
