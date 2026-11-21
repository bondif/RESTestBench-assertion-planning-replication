import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _login(username: str, password: str) -> str:
    """Return access token for given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict)
    assert "access_token" in data
    return data["access_token"]


def test_register_user_delete_and_verify_deletion():
    # 1. Register a new user
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"
    register_payload = {"email": email, "password": password}
    reg_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=register_payload)
    assert reg_resp.status_code == 200, f"Register failed: {reg_resp.text}"
    reg_data = reg_resp.json()
    assert isinstance(reg_data, dict)
    assert "id" in reg_data and isinstance(reg_data["id"], str)
    user_id = reg_data["id"]

    # 2. Authenticate as superuser
    admin_token = _login("admin@example.com", "password123")
    auth_headers = {"Authorization": f"Bearer {admin_token}"}

    # 3. Delete the newly created user using superuser token
    del_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}", headers=auth_headers
    )
    assert del_resp.status_code == 200, f"Delete failed: {del_resp.text}"
    del_data = del_resp.json()
    assert isinstance(del_data, dict)
    assert "message" in del_data
    assert del_data["message"] == "User deleted successfully"

    # 4. Verify the user was actually deleted by attempting to log in
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert login_resp.status_code == 400, f"Expected 400, got {login_resp.status_code}"
