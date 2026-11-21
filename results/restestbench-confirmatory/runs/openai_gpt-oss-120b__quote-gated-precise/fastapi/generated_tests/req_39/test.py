import uuid
import random
import string

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    """Generate a unique email address for testing."""
    unique_part = uuid.uuid4().hex
    return f"user_{unique_part}@example.com"


def _random_password(length: int = 12) -> str:
    """Generate a random password that satisfies the API's length constraints."""
    chars = string.ascii_letters + string.digits + string.punctuation
    return "".join(random.choice(chars) for _ in range(length))


@pytest.mark.parametrize("email,password", [(None, None)])
def test_user_signup_login_delete_flow(email, password):
    """
    End‑to‑end flow:
    1. Register a new user via the public signup endpoint.
    2. Authenticate to obtain an access token.
    3. Delete the authenticated user.
    4. Attempt to log in again with the same credentials.
    """
    # ------------------------------------------------------------------
    # 1. Register a new user
    # ------------------------------------------------------------------
    email = _random_email()
    password = _random_password()

    signup_payload = {
        "email": email,
        "password": password,
        # "full_name" is optional; omitted here
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload,
    )
    # No assertions are made per the empty `planned_assertions` list.

    # ------------------------------------------------------------------
    # 2. Authenticate (login) to obtain an access token
    # ------------------------------------------------------------------
    login_payload = {
        "username": email,
        "password": password,
        # The schema allows optional fields like grant_type, scope, etc.
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,  # form‑encoded as required by the spec
    )
    token_data = login_resp.json()
    access_token = token_data.get("access_token", "")

    # ------------------------------------------------------------------
    # 3. Delete the authenticated user (DELETE /users/me)
    # ------------------------------------------------------------------
    delete_headers = {"Authorization": f"Bearer {access_token}"}
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers=delete_headers,
    )
    # No assertions about status code or response body.

    # ------------------------------------------------------------------
    # 4. Attempt to log in again with the same (now deleted) credentials
    # ------------------------------------------------------------------
    retry_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
    )
    # The response is retrieved but not asserted against.
