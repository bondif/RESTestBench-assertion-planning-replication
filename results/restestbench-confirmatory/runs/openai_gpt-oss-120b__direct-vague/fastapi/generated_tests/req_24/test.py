```python
import uuid

import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_user_can_retrieve_self_by_id():
    # ---------- 1. Register a new user ----------
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"
    full_name = "Test User"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert isinstance(signup_data, dict)
    assert "id" in signup_data
    assert signup_data["email"] == email

    # ---------- 2. Obtain an access token ----------
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert token_resp.status_code == 200, f"Login failed: {token_resp.text}"
    token_data = token_resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 3. Retrieve current user (to get the UUID) ----------
    me_resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=auth_headers)
    assert me_resp.status_code == 200, f"/users/me failed: {me_resp.text}"
    me_data = me_resp.json()
    assert isinstance(me_data, dict)
    assert "id" in me_data
    user_id = me_data["id"]
    assert isinstance(user_id, str)

    # ---------- 4. Retrieve the same user by ID ----------
    get_resp = requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=auth_headers)
    assert get_resp.status_code == 200, f"GET /users/{{id}} failed: {get_resp.text}"
    user_data = get_resp.json()
    assert isinstance(user_data, dict)

    # ---------- 5. Validate returned data ----------
    # IDs must match
    assert user_data["id"] == user_id
    # Email must be the one we registered
    assert user_data["email"] == email
    # Full name, if present, must match
    if "full_name" in user_data:
        assert user_data["full_name"] == full_name
    # Types
    assert isinstance(user
