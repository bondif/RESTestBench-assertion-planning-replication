import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str | None = None) -> dict:
    """Register a normal user via the public signup endpoint."""
    payload = {"email": email, "password": password}
    if full_name is not None:
        payload["full_name"] = full_name
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"
    data = resp.json()
    # Expected fields per UserPublic schema
    assert "id" in data and isinstance(data["id"], str)
    assert "email" in data and data["email"] == email
    return data


def _login_as_admin(username: str, password: str) -> str:
    """Obtain an access token for the admin user."""
    payload = {
        "grant_type": "password",
        "username": username,
        "password": password,
        "scope": "",
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=payload, headers=headers)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    return token_data["access_token"]


def _get_user_by_id(user_id: str, token: str) -> dict:
    """Retrieve a user by ID using the provided bearer token."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)
    assert 200 <= resp.status_code < 300, f"Get user failed: {resp.status_code} {resp.text}"
    return resp.json()


def test_register_user_and_retrieve_as_admin():
    # 1. Register a new normal user
    test_email = f"testuser-{uuid.uuid4()}@example.com"
    test_password = "StrongPass123!"
    created_user = _register_user(email=test_email, password=test_password, full_name="Test User")
    user_id = created_user["id"]
    assert isinstance(user_id, str), "User ID should be a string (UUID format)"

    # 2. Authenticate as superuser to obtain access token
    admin_token = _login_as_admin(username="admin@example.com", password="password123")
    assert isinstance(admin_token, str) and admin_token, "Access token must be a non‑empty string"

    # 3. Retrieve the newly created user by ID using admin token
    retrieved_user = _get_user_by_id(user_id=user_id, token=admin_token)

    # 4. Verify response structure and values
    assert isinstance(retrieved_user, dict), "Response body must be a JSON object"
    # Required fields
    for field in ("id", "email", "is_active"):
        assert field in retrieved_user, f"Missing field '{field}' in response"

    # Field type checks
    assert isinstance(retrieved_user["id"], str), "Field 'id' must be a string"
    assert isinstance(retrieved_user["email"], str), "Field 'email' must be a string"
    assert isinstance(retrieved_user["is_active"], bool), "Field 'is_active' must be a boolean"

    # Exact value checks
    assert retrieved_user["id"] == user_id, "Returned user ID does not match created user ID"
    assert retrieved_user["email"] == test_email, "Returned email does not match the registered email"
    assert retrieved_user["is_active"] is True, "Newly created user should be active"
