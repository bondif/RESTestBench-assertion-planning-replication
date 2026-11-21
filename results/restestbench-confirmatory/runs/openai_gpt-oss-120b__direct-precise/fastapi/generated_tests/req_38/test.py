import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_email(prefix: str) -> str:
    """Generate a unique email address for testing."""
    unique = uuid.uuid4().hex[:8]
    return f"{prefix}_{unique}@example.com"


def test_update_user_email_conflict():
    # ------------------------------------------------------------------
    # 1. Register two distinct users via the public signup endpoint
    # ------------------------------------------------------------------
    signup_url = f"{BASE_URL}/api/v1/users/signup"

    user1_email = _random_email("user1")
    user2_email = _random_email("user2")
    password = "StrongPass123!"

    # Register first user
    resp1 = requests.post(
        signup_url,
        json={"email": user1_email, "password": password, "full_name": "User One"},
    )
    assert resp1.status_code == 200, f"Signup user1 failed: {resp1.text}"
    data1 = resp1.json()
    assert isinstance(data1, dict)
    assert "id" in data1 and isinstance(data1["id"], str)
    assert data1.get("email") == user1_email

    # Register second user
    resp2 = requests.post(
        signup_url,
        json={"email": user2_email, "password": password, "full_name": "User Two"},
    )
    assert resp2.status_code == 200, f"Signup user2 failed: {resp2.text}"
    data2 = resp2.json()
    assert isinstance(data2, dict)
    assert "id" in data2 and isinstance(data2["id"], str)
    assert data2.get("email") == user2_email

    # ------------------------------------------------------------------
    # 2. Authenticate as the superuser to obtain an access token
    # ------------------------------------------------------------------
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_resp = requests.post(
        token_url,
        data={"username": "admin@example.com", "password": "password123"},
    )
    assert token_resp.status_code == 200, f"Login failed: {token_resp.text}"
    token_data = token_resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    access_token = token_data["access_token"]
    assert isinstance(access_token, str) and access_token

    # ------------------------------------------------------------------
    # 3. Attempt to update the first user's email to the second user's email
    # ------------------------------------------------------------------
    update_url = f"{BASE_URL}/api/v1/users/{data1['id']}"
    headers = {"Authorization": f"Bearer {access_token}"}
    update_payload = {"email": user2_email}

    update_resp = requests.patch(update_url, json=update_payload, headers=headers)

    # ------------------------------------------------------------------
    # 4. Verify conflict response
    # ------------------------------------------------------------------
    assert (
        update_resp.status_code == 409
    ), f"Expected 409 Conflict, got {update_resp.status_code}: {update_resp.text}"
    resp_json = update_resp.json()
    assert isinstance(resp_json, dict), "Response body is not a JSON object"
    assert "detail" in resp_json, "Missing 'detail' field in error response"
    assert (
        resp_json["detail"] == "User with this email already exists"
    ), f"Unexpected error detail: {resp_json['detail']}"
