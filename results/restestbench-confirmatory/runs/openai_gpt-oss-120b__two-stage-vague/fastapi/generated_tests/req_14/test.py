import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="function")
def user_credentials():
    """Create a new user and return its credentials."""
    email = f"test-{uuid.uuid4()}@example.com"
    password = "TestPass123!"
    full_name = "Test User"

    # Register the user (no authentication required)
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    # Pre‑condition: registration must succeed before we can continue.
    assert signup_resp.status_code == 200, "User registration failed"

    return {"email": email, "password": password}


def test_test_token_endpoint(user_credentials):
    """Verify that POST /api/v1/login/test-token works and returns the user's email."""
    # ------------------------------------------------------------------
    # 1. Obtain an access token via the OAuth2 password flow.
    # ------------------------------------------------------------------
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": user_credentials["email"],
            "password": user_credentials["password"],
        },
    )
    assert token_resp.status_code == 200, "Login failed"
    token_data = token_resp.json()
    assert "access_token" in token_data, "Token not present in login response"
    access_token = token_data["access_token"]

    # ------------------------------------------------------------------
    # 2. Call the test‑token endpoint with the obtained Bearer token.
    # ------------------------------------------------------------------
    test_token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/test-token",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    # Planned assertion: HTTP 200
    assert test_token_resp.status_code == 200

    # Planned assertion: response includes the authenticated user's email
    body = test_token_resp.json()
    assert "email" in body, "Response does not contain 'email' field"
    assert body["email"] == user_credentials["email"]
