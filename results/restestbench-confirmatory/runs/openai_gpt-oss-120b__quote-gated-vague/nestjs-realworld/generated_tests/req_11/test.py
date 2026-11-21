import uuid
import json

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_user():
    """Generate a unique user payload."""
    uid = uuid.uuid4().hex[:8]
    return {
        "username": f"user_{uid}",
        "email": f"user_{uid}@example.com",
        "password": "Password123!"
    }


def test_user_login_password_verification():
    """
    Verify that a user can log in with the correct password.
    The test registers a new user, then attempts to log in with the same credentials.
    Expected behavior (as per the planned assertion) is that login succeeds and returns
    a user object containing a non‑empty authentication token.
    """
    user = _random_user()

    # Register the user
    register_resp = requests.post(
        f"{BASE_URL}/users",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"user": user}),
    )
    assert register_resp.status_code == 201, "User registration should succeed"
    reg_json = register_resp.json()
    assert "user" in reg_json, "Response must contain a 'user' object"
    assert "token" in reg_json["user"], "Registered user should receive a token"
    assert reg_json["user"]["email"] == user["email"]
    assert reg_json["user"]["username"] == user["username"]
    assert isinstance(reg_json["user"]["token"], str) and reg_json["user"]["token"]

    # Log in with the same credentials
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"user": {"email": user["email"], "password": user["password"]}}),
    )
    # The spec allows 200 or 201 for a successful login
    assert login_resp.status_code in (200, 201), "Login should be successful"
    login_json = login_resp.json()
    assert "user" in login_json, "Login response must contain a 'user' object"
    assert "token" in login_json["user"], "Login should return an authentication token"
    assert isinstance(login_json["user"]["token"], str) and login_json["user"]["token"]
    # Verify that the returned email matches the one used for login
    assert login_json["user"]["email"] == user["email"]
