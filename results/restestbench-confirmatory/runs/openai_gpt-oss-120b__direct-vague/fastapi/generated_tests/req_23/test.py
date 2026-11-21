import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def _login_admin():
    """Obtain an access token for the admin user."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD,
        "grant_type": "password",
    }
    resp = requests.post(url, data=data)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    json_resp = resp.json()
    assert "access_token" in json_resp, "Missing access_token in login response"
    assert isinstance(json_resp["access_token"], str), "access_token is not a string"
    # token_type defaults to "bearer" per spec, but we check if present
    token_type = json_resp.get("token_type", "bearer")
    assert token_type.lower() == "bearer", f"Unexpected token_type: {token_type}"
    return json_resp["access_token"]


def _create_user(token, email, password, full_name=None):
    """Create a new user using the admin token."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
    }
    if full_name is not None:
        payload["full_name"] = full_name
    resp = requests.post(url, json=payload, headers=headers)
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    user = resp.json()
    # Basic schema validation
    for key in ("email", "id"):
        assert key in user, f"Created user missing '{key}'"
    assert user["email"] == email, "Created user email mismatch"
    assert isinstance(user["id"], str), "User id is not a string"
    return user


def test_admin_can_retrieve_registered_user_by_id():
    # Step 1: Login as admin
    token = _login_admin()

    # Step 2: Create a new user to have a known ID
    unique_email = f"testuser_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"
    created_user = _create_user(token, unique_email, password, full_name)

    user_id = created_user["id"]

    # Step 3: Retrieve the user by ID
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers)

    # Assertions on the GET response
    assert resp.status_code == 200, f"GET user failed: {resp.text}"
    user = resp.json()

    # Verify response structure and types
    expected_keys = {"email", "id", "is_active", "is_superuser", "full_name"}
    assert expected_keys.issubset(user.keys()), f"Response missing keys: {expected_keys - user.keys()}"

    assert user["email"] == unique_email, "Email does not match the created user"
    assert user["id"] == user_id, "User ID does not match the requested ID"
    assert isinstance(user["is_active"], bool), "is_active is not a boolean"
    assert isinstance(user["is_superuser"], bool), "is_superuser is not a boolean"
    # full_name may be null if not set; we set it, so check equality
    assert user["full_name"] == full_name, "full_name does not match the created user"
