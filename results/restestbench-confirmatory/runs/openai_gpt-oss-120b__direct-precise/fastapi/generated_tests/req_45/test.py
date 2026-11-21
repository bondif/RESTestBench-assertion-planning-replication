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
    assert "access_token" in data, "Token not in login response"
    token = data["access_token"]
    assert isinstance(token, str) and token, "Invalid access token"
    return token


def test_user_deletion_cascades_item_not_found():
    # 1. Register a new user
    email = f"testuser_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    user_data = resp.json()
    # verify response structure
    assert isinstance(user_data, dict)
    assert "id" in user_data and isinstance(user_data["id"], str)
    assert user_data.get("email") == email
    user_id = user_data["id"]

    # 2. Authenticate the new user
    user_token = _login(email, password)

    # 3. Create an item with the user token
    item_payload = {"title": "Test Item", "description": "A test item"}
    headers = {"Authorization": f"Bearer {user_token}"}
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=item_payload, headers=headers)
    assert resp.status_code == 200, f"Create item failed: {resp.text}"
    item_data = resp.json()
    assert isinstance(item_data, dict)
    assert "id" in item_data and isinstance(item_data["id"], str)
    assert item_data.get("title") == item_payload["title"]
    item_id = item_data["id"]

    # 4. Login as superuser
    super_token = _login("admin@example.com", "password123")
    super_headers = {"Authorization": f"Bearer {super_token}"}

    # 5. Delete the newly created user using superuser token
    resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}", headers=super_headers
    )
    assert resp.status_code == 200, f"Delete user failed: {resp.text}"
    del_msg = resp.json()
    assert isinstance(del_msg, dict)
    assert del_msg.get("message") == "User deleted successfully"

    # 6. Attempt to GET the previously created item with superuser token
    resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}", headers=super_headers
    )
    assert resp.status_code == 404, f"Expected 404, got {resp.status_code}: {resp.text}"
    error_body = resp.json()
    assert isinstance(error_body, dict)
    assert error_body.get("detail") == "Item not found"
