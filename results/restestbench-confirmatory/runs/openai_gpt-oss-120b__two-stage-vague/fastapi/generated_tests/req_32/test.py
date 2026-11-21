import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup(email: str, password: str, full_name: str = "Test User"):
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic


def _login(username: str, password: str) -> str:
    """Obtain an access token using the password‑grant flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def _patch_me(token: str, payload: dict):
    """Patch the authenticated user's own profile."""
    return requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=payload,
        headers={"Authorization": f"Bearer {token}"},
    )


def _get_me(token: str):
    """Retrieve the authenticated user's own profile."""
    resp = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    resp.raise_for_status()
    return resp.json()  # UserPublic


def test_email_update_conflict():
    """
    Verify that:
    1. An authenticated user can change their email to a new, unused address (200 response).
    2. Changing the email to one already used by another account yields a 422 error.
    3. The other account's email remains unchanged after the conflict.
    """
    # ----------------------------------------------------------------------
    # Setup: create two distinct users
    # ----------------------------------------------------------------------
    pwd = "StrongPass123!"
    email_a = f"user_a_{uuid.uuid4().hex}@example.com"
    email_b = f"user_b_{uuid.uuid4().hex}@example.com"

    _signup(email=email_a, password=pwd)
    _signup(email=email_b, password=pwd)

    token_a = _login(username=email_a, password=pwd)
    token_b = _login(username=email_b, password=pwd)

    # ----------------------------------------------------------------------
    # 1. Successful email change for user A
    # ----------------------------------------------------------------------
    new_email = f"new_{uuid.uuid4().hex}@example.com"
    resp_success = _patch_me(token=token_a, payload={"email": new_email})

    # Assertion for claim 1
    assert resp_success.status_code == 200, "Expected 200 when updating to an unused email"
    data_success = resp_success.json()
    assert data_success.get("email") == new_email, "Response should contain the updated email"

    # ----------------------------------------------------------------------
    # 2. Attempt to set user A's email to user B's existing email (conflict)
    # ----------------------------------------------------------------------
    resp_conflict = _patch_me(token=token_a, payload={"email": email_b})

    # Assertion for claim 2
    assert resp_conflict.status_code == 422, "Expected 422 when updating to an already‑registered email"

    # ----------------------------------------------------------------------
    # 3. Verify user B's email is still unchanged
    # ----------------------------------------------------------------------
    user_b_profile = _get_me(token=token_b)

    # Assertion for claim 3
    assert user_b_profile.get("email") == email_b, "Other account's email must remain unchanged after conflict"
