import uuid

import pytest
import requests


def test_superuser_create_user():
    base_url = "http://localhost:8000"

    # ---- Step 1: Authenticate as superuser ----
    login_response = requests.post(
        f"{base_url}/api/v1/login/access-token",
        data={"username": "admin@example.com", "password": "password123"},
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_json = login_response.json()
    assert "access_token" in login_json, "Missing access_token in login response"
    access_token = login_json["access_token"]
    assert isinstance(access_token, str) and access_token, "Invalid access_token value"

    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---- Step 2: Create a new user as superuser ----
    new_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    new_user_payload = {
        "email": new_email,
        "password": "TestPass123!",
        "full_name": "Test User",
    }

    create_response = requests.post(
        f"{base_url}/api/v1/users/",
        json=new_user_payload,
        headers=auth_headers,
    )
    assert create_response.status_code == 200, f"User creation failed: {create_response.text}"
    user_data = create_response.json()

    # ---- Step 3: Validate response structure and values ----
    # Required fields
    for field in ("email", "id"):
        assert field in user_data, f"Missing field '{field}' in response"

    # Email matches input
    assert user_data["email"] == new_email, "Email in response does not match input"

    # ID is a valid UUID
    try:
        uuid.UUID(user_data["id"])
    except Exception as exc:
        pytest.fail(f"User ID is not a valid UUID: {exc}")

    # Default boolean fields
    assert user_data.get("is_active") is True, "is_active should be True by default"
    assert user_data.get("is_superuser") is False, "is_superuser should be False by default"

    # Full name matches input
    assert user_data.get("full_name") == "Test User", "full_name does not match input"
