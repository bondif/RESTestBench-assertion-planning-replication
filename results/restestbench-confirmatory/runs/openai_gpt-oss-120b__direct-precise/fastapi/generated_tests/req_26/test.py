import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _login_as_superuser() -> str:
    """Return a bearer token for the default superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(login_url, data=payload, timeout=10)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "access_token" in data, "access_token missing in login response"
    return data["access_token"]


def _create_user(token: str, email: str, password: str) -> requests.Response:
    """Create a user via the admin endpoint."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload, headers=headers, timeout=10)


def test_create_user_duplicate_returns_400_and_no_id():
    # 1. Authenticate as superuser
    token = _login_as_superuser()

    # 2. Generate unique email for the new user
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    user_password = "TestPass123!"

    # 3. Create the user for the first time – should succeed
    first_resp = _create_user(token, unique_email, user_password)
    assert first_resp.status_code == 200, (
        f"First user creation failed: {first_resp.status_code} {first_resp.text}"
    )
    first_data = first_resp.json()
    # Verify expected fields are present
    assert isinstance(first_data, dict), "First response JSON is not an object"
    assert "id" in first_data, "Created user response missing 'id'"
    assert first_data.get("email") == unique_email, "Created user email mismatch"

    # 4. Attempt to create the same user again – should fail with 400
    duplicate_resp = _create_user(token, unique_email, user_password)
    assert duplicate_resp.status_code == 400, (
        f"Duplicate user creation did not return 400: {duplicate_resp.status_code} {duplicate_resp.text}"
    )

    # 5. Ensure the response body does not contain an '_id' field
    try:
        dup_data = duplicate_resp.json()
    except ValueError:
        dup_data = {}
    assert isinstance(dup_data, dict), "Duplicate response JSON is not an object"
    assert "_id" not in dup_data, "Duplicate response should not contain '_id' field"
