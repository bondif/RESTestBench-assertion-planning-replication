import pytest
import requests


BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
ME_URL = f"{BASE_URL}/api/v1/users/me"

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def test_superuser_me_profile():
    # 1. Authenticate as superuser and obtain access token
    login_response = requests.post(
        LOGIN_URL,
        data={
            "username": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD,
        },
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_json = login_response.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "Missing access_token in login response"
    assert isinstance(login_json["access_token"], str) and login_json["access_token"], "access_token is empty"
    token_type = login_json.get("token_type", "bearer")
    assert isinstance(token_type, str) and token_type.lower() == "bearer", "Unexpected token_type"

    access_token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Retrieve the current user's profile
    me_response = requests.get(ME_URL, headers=auth_headers)
    assert me_response.status_code == 200, f"Me endpoint failed: {me_response.text}"
    me_json = me_response.json()
    assert isinstance(me_json, dict), "Me response is not a JSON object"
    # Verify response body is present (non‑empty)
    assert me_json, "Me response JSON is empty"

    # Verify required fields and their types
    for field in ("email", "is_active", "is_superuser"):
        assert field in me_json, f"Missing field '{field}' in Me response"

    assert isinstance(me_json["email"], str), "email is not a string"
    assert isinstance(me_json["is_active"], bool), "is_active is not a boolean"
    assert isinstance(me_json["is_superuser"], bool), "is_superuser is not a boolean"

    # Verify field values
    assert me_json["email"] == ADMIN_EMAIL, "Email does not match the configured superuser"
    assert me_json["is_active"] is True, "Superuser is_active should be True"
    assert me_json["is_superuser"] is True, "Superuser is_superuser should be True"
