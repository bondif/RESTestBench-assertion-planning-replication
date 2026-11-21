import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _generate_user_data():
    unique = uuid.uuid4().hex
    return {
        "email": f"test_{unique}@example.com",
        "password": "TestPass123!",
        "full_name": "Test User",
    }


def _register_user(user_data):
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=user_data,
        timeout=10,
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    # ensure required fields are present
    assert "email" in data and data["email"] == user_data["email"]
    assert "id" in data
    return data


def _login_user(email, password):
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": email,
            "password": password,
        },
        timeout=10,
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data
    return token_data["access_token"]


def _get_me(token):
    resp = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    assert resp.status_code == 200, f"/users/me failed: {resp.text}"
    return resp.json()


def test_read_me_endpoint_returns_correct_profile():
    # 1. Create a new user
    user_data = _generate_user_data()
    _register_user(user_data)

    # 2. Authenticate and obtain access token
    token = _login_user(user_data["email"], user_data["password"])

    # 3. Call the read‑me endpoint
    profile = _get_me(token)

    # 4. Assertions on the returned profile
    #   - email matches the one we registered
    assert profile.get("email") == user_data["email"]
    #   - user is active
    assert profile.get("is_active") is True
    #   - user is not a superuser
    assert profile.get("is_superuser") is False
    #   - id field exists and looks like a UUID
    assert "id" in profile
    try:
        uuid.UUID(profile["id"])
    except Exception as exc:
        pytest.fail(f"User id is not a valid UUID: {profile['id']} ({exc})")
