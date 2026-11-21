import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def registered_user():
    """
    Register a new user that will be used for the login tests.
    Returns a dict with the user's email, password and username.
    """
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
    # The spec defines a 201 response for successful registration.
    assert resp.status_code == 201, "User registration failed"
    return {"username": username, "email": email, "password": password}


def test_successful_login_returns_token(registered_user):
    """POST /users/login with correct credentials returns a token."""
    payload = {
        "user": {
            "email": registered_user["email"],
            "password": registered_user["password"],
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)

    # Claim: returns a 200 or 201 response containing a 'user' object with a non‑empty 'token' field
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert "user" in data
    assert "token" in data["user"]
    assert data["user"]["token"]  # non‑empty token


def test_login_incorrect_password_returns_401(registered_user):
    """POST /users/login with a correct email but wrong password returns 401."""
    payload = {
        "user": {
            "email": registered_user["email"],
            "password": "WrongPassword!",
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)

    # Claim: returns a 401 Unauthorized response
    assert resp.status_code == 401


def test_login_missing_password_returns_422(registered_user):
    """POST /users/login with missing password returns 422."""
    payload = {
        "user": {
            "email": registered_user["email"]
            # password omitted
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)

    # Claim: returns a 422 GenericError response
    assert resp.status_code == 422


def test_login_missing_email_returns_422(registered_user):
    """POST /users/login with missing email returns 422."""
    payload = {
        "user": {
            "password": registered_user["password"]
            # email omitted
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)

    # Claim: returns a 422 GenericError response
    assert resp.status_code == 422


def test_token_can_access_protected_endpoint(registered_user):
    """The token from a successful login can be used to call GET /user."""
    # First, obtain a token via a successful login
    login_payload = {
        "user": {
            "email": registered_user["email"],
            "password": registered_user["password"],
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code in (200, 201)
    token = login_resp.json()["user"]["token"]
    assert token  # ensure token is non‑empty

    # Use the token to call a protected endpoint
    headers = {"Authorization": f"Token {token}"}
    user_resp = requests.get(f"{BASE_URL}/user", headers=headers)

    # Claim: protected endpoint returns 200 with the current user's data
    assert user_resp.status_code == 200
    data = user_resp.json()
    assert "user" in data
    # Basic sanity check that the returned user matches the one we logged in as
    assert data["user"]["email"] == registered_user["email"]
    assert data["user"]["username"] == registered_user["username"]
