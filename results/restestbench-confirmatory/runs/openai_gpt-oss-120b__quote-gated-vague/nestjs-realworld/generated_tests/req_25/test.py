import uuid

import jwt
import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture
def new_user():
    """Create a fresh user and return its credentials."""
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "Password123!"

    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }

    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # The spec allows 201 or 200 for a successful registration.
    assert resp.status_code in (200, 201), f"Unexpected status {resp.status_code}"
    return {"username": username, "email": email, "password": password}


def test_jwt_contains_user_id_and_username(new_user):
    """
    Verify that the JWT token returned after login contains both a user ID
    and the correct username in its payload.
    """
    # ---- Login --------------------------------------------------------------
    login_payload = {
        "user": {
            "email": new_user["email"],
            "password": new_user["password"],
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.status_code}"

    data = login_resp.json()
    # According to the OpenAPI spec the token is inside the wrapped "user" object.
    token = data["user"]["token"]
    assert isinstance(token, str) and token, "Token is missing or not a string"

    # ---- Decode JWT (without signature verification) -----------------------
    # The token is expected to be a JWT; we decode it without verifying the signature
    # because the secret key is not known in the test environment.
    payload = jwt.decode(token, options={"verify_signature": False})

    # ---- Assertions defined in the requirement -------------------------------
    # 1. The payload must include a user ID.
    assert "id" in payload, "JWT payload does not contain a user ID ('id' claim)"
    # The ID can be either an int or a string; we only require its presence.
    assert payload["id"] is not None, "User ID claim is None"

    # 2. The payload must include the username and it must match the one we registered.
    assert "username" in payload, "JWT payload does not contain a username claim"
    assert payload["username"] == new_user["username"], (
        f"Username in token ({payload['username']}) does not match expected "
        f"({new_user['username']})"
    )
