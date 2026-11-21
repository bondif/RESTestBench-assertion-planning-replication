import uuid

import jwt
import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    """Helper to register a new user and return the parsed JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"Unexpected status {resp.status_code}: {resp.text}"
    data = resp.json()
    # The spec wraps the user object under the "user" key
    assert isinstance(data, dict) and "user" in data, "Response missing 'user' key"
    return data["user"]


def test_jwt_contains_user_id_and_username():
    # ----------------------------------------------------------------------
    # Arrange – create a unique user
    # ----------------------------------------------------------------------
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"{username}@example.com"
    password = "Password123!"

    user_info = _register_user(username, email, password)

    # ----------------------------------------------------------------------
    # Act – extract and decode the JWT token
    # ----------------------------------------------------------------------
    assert "token" in user_info, "User response does not contain a JWT token"
    token = user_info["token"]
    assert isinstance(token, str) and token.count(".") == 2, "Token does not look like a JWT"

    # Decode without verifying the signature (secret is unknown in test env)
    payload = jwt.decode(token, options={"verify_signature": False})

    # ----------------------------------------------------------------------
    # Assert – payload contains expected fields with correct values
    # ----------------------------------------------------------------------
    # username must be present and match the one we registered
    assert "username" in payload, "JWT payload missing 'username'"
    assert payload["username"] == username, (
        f"JWT username mismatch: expected {username}, got {payload['username']}"
    )

    # id (user identifier) should be present and be a positive integer
    assert "id" in payload, "JWT payload missing 'id'"
    user_id = payload["id"]
    assert isinstance(user_id, int), f"JWT 'id' is not int: {type(user_id)}"
    assert user_id > 0, f"JWT 'id' is not a positive integer: {user_id}"
