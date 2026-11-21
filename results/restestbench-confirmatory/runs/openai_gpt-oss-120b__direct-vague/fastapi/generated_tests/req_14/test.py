import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _generate_user():
    """Create a unique user via the public signup endpoint."""
    email = f"test_user_{uuid.uuid4().hex[:12]}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
        timeout=10,
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    # Verify response structure
    assert isinstance(data, dict)
    assert "email" in data and isinstance(data["email"], str)
    assert "id" in data and isinstance(data["id"], str)
    assert data["email"] == email
    return {"email": email, "password": password, "full_name": full_name, "id": data["id"]}


def _obtain_access_token(email: str, password: str) -> str:
    """Login via OAuth2 password flow and return the access token."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    resp = requests.post(login_url, data=payload, timeout=10)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    return token_data["access_token"]


def _test_token_endpoint(access_token: str) -> dict:
    """Call the test-token endpoint and return the parsed JSON."""
    url = f"{BASE_URL}/api/v1/login/test-token"
    headers = {"Authorization": f"Bearer {access_token}"}
    resp = requests.post(url, headers=headers, timeout=10)
    assert resp.status_code == 200, f"Test-token endpoint failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict)
    return data


def test_login_access_token_and_test_token_endpoint():
    # 1. Register a fresh user
    user = _generate_user()

    # 2. Obtain an access token for the newly created user
    token = _obtain_access_token(user["email"], user["password"])

    # 3. Verify the test-token endpoint returns the correct user information
    user_info = _test_token_endpoint(token)

    # Expected fields according to UserPublic schema
    expected_fields = {"email", "id", "is_active", "is_superuser", "full_name"}
    assert expected_fields.issubset(user_info.keys()), "Missing expected fields in response"

    # Validate types
    assert isinstance(user_info["email"], str)
    assert isinstance(user_info["id"], str)
    assert isinstance(user_info["is_active"], bool)
    assert isinstance(user_info["is_superuser"], bool)
    # full_name can be None or str
    assert user_info["full_name"] is None or isinstance(user_info["full_name"], str)

    # Validate actual values
    assert user_info["email"] == user["email"]
    assert user_info["id"] == user["id"]
