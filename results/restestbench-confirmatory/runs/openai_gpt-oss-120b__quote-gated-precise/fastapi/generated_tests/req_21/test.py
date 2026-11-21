import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_register_login_and_read_current_user():
    # Arrange: create unique test credentials
    email = f"test-{uuid.uuid4()}@example.com"
    password = "TestPass123!"

    # Act: register the user
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    # (No explicit assertion on registration response per the planned assertions)

    # Act: obtain an access token via login
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    token_data = token_resp.json()
    access_token = token_data["access_token"]

    # Act: retrieve the authenticated user's profile
    profile_resp = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    # Assert: response body is present (non‑empty)
    assert profile_resp.content, "Response body should not be empty"

    # Parse JSON once for the remaining assertions
    profile_json = profile_resp.json()

    # Assert: is_active is True
    assert profile_json.get("is_active") is True, "User should be active"

    # Assert: is_superuser is False
    assert profile_json.get("is_superuser") is False, "User should not be a superuser"

    # Assert: email matches the one used during registration
    assert profile_json.get("email") == email, "Email should match the registered email"
