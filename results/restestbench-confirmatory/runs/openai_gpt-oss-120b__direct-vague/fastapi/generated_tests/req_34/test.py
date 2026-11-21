import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def is_valid_uuid(value: str) -> bool:
    try:
        uuid.UUID(value)
        return True
    except Exception:
        return False


def test_user_registration_flow():
    # ---------- 1. Register a new user ----------
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123"
    full_name = "Test User"

    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }

    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup", json=register_payload, timeout=10
    )
    assert register_resp.status_code == 200, f"Unexpected status: {register_resp.text}"

    user_data = register_resp.json()
    assert isinstance(user_data, dict)

    # Verify required fields
    assert user_data["email"] == email
    assert "id" in user_data and isinstance(user_data["id"], str)
    assert is_valid_uuid(user_data["id"]), "User id is not a valid UUID"
    assert user_data.get("full_name") == full_name
    assert isinstance(user_data.get("is_active"), bool)
    assert isinstance(user_data.get("is_superuser"), bool)

    # ---------- 2. Log in with the newly created user ----------
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
        timeout=10,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"

    token_data = login_resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    # token_type defaults to "bearer" per spec
    assert token_data.get("token_type", "bearer") == "bearer"

    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 3. Verify the token works (test-token endpoint) ----------
    test_token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/test-token", headers=auth_headers, timeout=10
    )
    assert test_token_resp.status_code == 200, f"Token test failed: {test_token_resp.text}"

    token_user = test_token_resp.json()
    assert isinstance(token_user, dict)
    assert token_user["email"] == email
    assert token_user["id"] == user_data["id"]
    # Optional fields may be present; ensure they match if provided
    if "full_name" in token_user:
        assert token_user["full_name"] == full_name
