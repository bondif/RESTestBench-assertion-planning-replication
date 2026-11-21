import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Unexpected status {resp.status_code} on signup"
    data = resp.json()
    # Validate minimal UserPublic schema
    assert isinstance(data, dict)
    assert "email" in data and data["email"] == email
    assert "id" in data and isinstance(data["id"], str)
    return data


def _login_user(email: str, password: str) -> str:
    """Login and return the access token."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Unexpected status {resp.status_code} on login"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    return token_data["access_token"]


def _delete_self(token: str) -> dict:
    """Delete the authenticated user (me) and return the parsed JSON response."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert resp.status_code == 200, f"Unexpected status {resp.status_code} on delete"
    data = resp.json()
    assert isinstance(data, dict)
    assert "message" in data and isinstance(data["message"], str)
    return data


def test_user_can_delete_own_account():
    # 1. Create a unique test user
    test_email = f"test_user_{uuid.uuid4().hex[:12]}@example.com"
    test_password = "StrongPass123!"
    test_full_name = "Test User"

    _register_user(test_email, test_password, test_full_name)

    # 2. Log in to obtain an access token
    token = _login_user(test_email, test_password)

    # 3. Delete the user via the /me endpoint
    delete_response = _delete_self(token)

    # 4. Verify the delete response contains a meaningful message
    assert delete_response["message"].lower() in {
        "user deleted",
        "deleted",
        "success",
    }

    # 5. Ensure the token is now invalid (optional strict check)
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)
    # The API should reject the request; typical status is 401 Unauthorized
    assert resp.status_code in {401, 403}, (
        f"Expected token to be invalid after deletion, got {resp.status_code}"
    )
