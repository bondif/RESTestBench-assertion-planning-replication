```python
import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _login(email: str, password: str) -> str:
    """Return access token for given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed for {email}"
    data = resp.json()
    assert "access_token" in data, "Token not present in login response"
    return data["access_token"]


def _create_user(admin_headers: dict, email: str, password: str) -> dict:
    """Create a regular user via the admin‑protected endpoint."""
    payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
        "is_superuser": False,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/", json=payload, headers=admin_headers)
    assert resp.status_code == 200, "User creation failed"
    user = resp.json()
    # Verify required fields
    assert "id" in user and isinstance(user["id"], str)
    assert user["email"] == email
    return user


def _create_item(user_headers: dict, title: str, description: str | None = None) -> dict:
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=user_headers)
    assert resp.status_code == 200, "Item creation failed"
    item = resp.json()
    assert "id" in item and isinstance(item["id"], str)
    assert item["title"] == title
    return item


def _get_item(user_headers: dict, item_id: str) -> requests.Response:
    return requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=user_headers)


def _delete_user(admin_headers: dict, user_id: str) -> dict:
    resp = requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=admin_headers)
    assert resp.status_code == 200, "User deletion failed"
    msg = resp.json()
    assert "message" in msg
    return msg


def test_admin_deleting_user_also_deletes_their_items():
    # 1. Admin login
    admin_token = _login("admin@example.com", "password123")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # 2. Create a regular user
    test_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    test_password = "TestPass123!"
    user_info = _create_user(admin_headers, test_email, test_password)
    user_id = user_info["id"]

    # 3. Login as the new user
    user_token = _login(test_email, test_password)
    user_headers = {"Authorization": f"Bearer {user_token}"}

    # 4. Create two items owned by the new user
    item1 = _create_item(user_headers, title="Item One")
    item2 = _create_item(user_headers, title="Item Two")
    item_ids = [item1["id
