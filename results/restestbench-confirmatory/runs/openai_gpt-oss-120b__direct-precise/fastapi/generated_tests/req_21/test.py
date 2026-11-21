import uuid

import pytest
import requests


@pytest.mark.parametrize("base_url", ["http://localhost:8000"])
def test_register_login_and_read_current_user(base_url):
    # ---------- 1. Register a new user ----------
    email = f"test_{uuid.uuid4()}@example.com"
    password = "TestPass123!"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    register_resp = requests.post(
        f"{base_url}/api/v1/users/signup",
        json=register_payload,
        timeout=10,
    )
    assert register_resp.status_code == 200, f"Register failed: {register_resp.text}"
    reg_json = register_resp.json()
    # basic structure checks
    assert isinstance(reg_json, dict), "Register response is not a JSON object"
    assert "email" in reg_json and reg_json["email"] == email, "Email mismatch after registration"
    assert "id" in reg_json and isinstance(reg_json["id"], str), "Missing or invalid user id"
    # optional fields may be present
    assert reg_json.get("is_active", True) is True, "New user should be active"
    assert reg_json.get("is_superuser", False) is False, "New user should not be superuser"

    # ---------- 2. Obtain access token via login ----------
    login_payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    login_resp = requests.post(
        f"{base_url}/api/v1/login/access-token",
        data=login_payload,
        timeout=10,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "Missing access_token in login response"
    token = login_json["access_token"]
    assert isinstance(token, str) and token, "access_token is empty or not a string"

    # ---------- 3. Retrieve current user profile ----------
    headers = {"Authorization": f"Bearer {token}"}
    profile_resp = requests.get(
        f"{base_url}/api/v1/users/me",
        headers=headers,
        timeout=10,
    )
    assert profile_resp.status_code == 200, f"Profile request failed: {profile_resp.text}"
    profile_json = profile_resp.json()
    # Ensure response body is present and non‑empty
    assert isinstance(profile_json, dict) and profile_json, "Profile response JSON is empty"
    # Verify required fields and their values
    assert "email" in profile_json, "Profile missing email field"
    assert profile_json["email"] == email, "Profile email does not match registered email"
    assert "is_active" in profile_json, "Profile missing is_active field"
    assert profile_json["is_active"] is True, "Profile is_active should be True"
    assert "is_superuser" in profile_json, "Profile missing is_superuser field"
    assert profile_json["is_superuser"] is False, "Profile is_superuser should be False"
    # Additional sanity checks
    assert "id" in profile_json and isinstance(profile_json["id"], str), "Profile missing valid id"
