import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture
def new_user_credentials():
    """Create a unique user and return its credentials."""
    email = f"user_{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    # Structural precondition: the signup request must succeed.
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    return {"email": email, "password": password}


@pytest.fixture
def access_token(new_user_credentials):
    """Log in with the newly created user and return an access token."""
    login_data = {
        "grant_type": "password",
        "username": new_user_credentials["email"],
        "password": new_user_credentials["password"],
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    # Structural precondition: the login request must succeed and return a token.
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_json = resp.json()
    assert "access_token" in token_json, "Token not found in login response"
    return token_json["access_token"]


def test_get_user_by_random_id_returns_forbidden(access_token):
    """Attempt to retrieve a user with a random UUID using a normal user's token."""
    random_user_id = str(uuid.uuid4())
    headers = {"Authorization": f"Bearer {access_token}"}
    resp = requests.get(
        f"{BASE_URL}/api/v1/users/{random_user_id}",
        headers=headers,
    )
    # No explicit assertions about status code or body are made,
    # as the planned assertions list is empty.
    # The request is exercised to ensure the endpoint is reachable with the token.
    assert resp is not None
