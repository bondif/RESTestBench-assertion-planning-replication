import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    return f"{uuid.uuid4().hex}@example.com"


def _random_password() -> str:
    # Meets the 8‑40 character requirement
    return "Password123!"


@pytest.mark.parametrize("initial_full_name", ["Test User"])
def test_register_update_profile(initial_full_name):
    # ---------- Register a new user ----------
    signup_payload = {
        "email": _random_email(),
        "password": _random_password(),
        "full_name": initial_full_name,
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup", json=signup_payload, timeout=10
    )
    # No assertions required per the empty `planned_assertions` list

    # ---------- Obtain an access token ----------
    token_payload = {
        "username": signup_payload["email"],
        "password": signup_payload["password"],
    }
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,
        timeout=10,
    )
    access_token = token_resp.json().get("access_token")

    # ---------- Update the authenticated user's profile ----------
    update_payload = {
        "email": _random_email(),
        "full_name": "Updated Name",
    }
    headers = {"Authorization": f"Bearer {access_token}"}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=headers,
        timeout=10,
    )
    # No assertions required per the empty `planned_assertions` list
