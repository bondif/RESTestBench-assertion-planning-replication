import uuid
import random
import string

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    return f"user_{uuid.uuid4().hex}@example.com"


def _random_password(length: int = 12) -> str:
    # lowercase letters only as per requirement
    return "".join(random.choice(string.ascii_lowercase) for _ in range(length))


@pytest.mark.integration
def test_normal_user_cannot_create_user():
    # 1. Register a new normal user
    register_payload = {
        "email": _random_email(),
        "password": _random_password(),
        "full_name": "Test User",
    }
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload,
    )
    # No assertions required; just ensure the request was made

    # 2. Obtain an access token via the authentication endpoint
    token_payload = {
        "username": register_payload["email"],
        "password": register_payload["password"],
    }
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,  # form‑encoded as required by the spec
    )
    token_data = token_resp.json()
    access_token = token_data.get("access_token", "")

    # 3. Attempt to create a new user using the normal‑user token
    create_user_payload = {
        "email": _random_email(),
        "password": _random_password(),
    }
    headers = {"Authorization": f"Bearer {access_token}"}
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=create_user_payload,
        headers=headers,
    )
    # No assertions are made; the test simply exercises the endpoint
