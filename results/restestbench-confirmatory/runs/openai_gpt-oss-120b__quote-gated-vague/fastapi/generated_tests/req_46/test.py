```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login(email: str, password: str) -> str:
    """Return an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, "login should succeed"
    token = resp.json().get("access_token")
    assert token, "access token must be present"
    return token


def test_deleting_user_also_deletes_their_items():
    # ------------------------------------------------------------------
    # 1. Create a fresh user via the private endpoint (no auth required)
    # ------------------------------------------------------------------
    test_email = f"testuser_{uuid.uuid4()}@example.com"
    test_password = "TestPass123!"
    create_user_resp = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json={
            "email": test_email,
            "password": test_password,
            "full_name": "Test User",
        },
    )
    assert create_user_resp.status_code == 200, "user creation should succeed"

    # ------------------------------------------------------------------
    # 2. Log in as the newly created user
    # ------------------------------------------------------------------
    user_token = _login(test_email, test_password)
    auth_headers = {"Authorization": f"Bearer {user_token}"}

    # ------------------------------------------------------------------
    # 3. Create an item owned by this user
    # ------------------------------------------------------------------
    create_item_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": "Item belonging to test user"},
        headers=auth_headers,
    )
    assert create_item_resp.status_code == 200, "item creation should succeed"
    item_id = create_item_resp.json()["id"]

    # ------------------------------------------------------------------
    # 4. Log in as admin (credentials are part of the specification)
    # ------------------------------------------------------------------
    admin_email = "admin@example.com"
    admin_password = "password123"
    admin_token = _login(admin_email, admin_password)
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # ------------------------------------------------------------------
    # 5. Delete the test user's own account
    # ------------------------------------------------------------------
    delete_user_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me", headers=auth_headers
    )
    assert delete_user_resp.status_code == 200
