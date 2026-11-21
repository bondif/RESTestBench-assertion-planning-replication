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
    # Planned assertion: admin can authenticate
    assert resp.status_code == 200, "login should succeed"
    data = resp.json()
    assert "access_token" in data, "access token must be present"
    return data["access_token"]


def _create_private_user(email: str, password: str, full_name: str) -> dict:
    """Create a regular user via the private endpoint."""
    payload = {"email": email, "password": password, "full_name": full_name}
    resp = requests.post(f"{BASE_URL}/api/v1/private/users/", json=payload)
    resp.raise_for_status()
    return resp.json()  # contains at least id, email


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # contains id, title, owner_id, etc.


def _delete_user(token: str, user_id: str) -> requests.Response:
    """Delete a user using an admin token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)


def _get_item(token: str, item_id: str) -> requests.Response:
    """Retrieve an item by its ID."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def test_admin_deletes_user_and_items_are_removed():
    # ---- Admin authentication (planned assertion) ----
    admin_token = _login(email="admin@example.com", password="password123")

    # ---- Create a regular user ----
    user_email = f"user-{uuid.uuid4()}@example.com"
    user_password = "UserPass123!"
    user_full_name = "Test User"
    user_info = _create_private_user(
        email=user_email, password=user_password, full_name=user_full_name
    )
    user_id = user_info["id"]

    # ---- Authenticate as the new user ----
    user_token = _login(email=user_email, password=user_password)

    # ---- Create an item owned by the new user ----
    item = _create_item(token=user_token, title="Test Item", description="Owned by user")
    item_id = item["id"]

    # ---- Admin deletes the user ----
    del_resp = _delete_user(token=admin_token, user_id=user_id)
    assert del_resp.status_code == 200, "admin delete user should succeed"

    # ---- Verify the user's item is also deleted (planned assertion) ----
    get_item_resp = _get_item(token=admin_token, item_id=item_id)
    # The API does not define a 404 response schema; we assert the item is no longer
    # retrievable by ensuring the status is not 200.
    assert get_item_resp
