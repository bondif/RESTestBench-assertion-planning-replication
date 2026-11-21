import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str | None = None) -> dict:
    """Register a new user via the public signup endpoint."""
    payload = {"email": email, "password": password}
    if full_name is not None:
        payload["full_name"] = full_name
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    resp.raise_for_status()
    return resp.json()  # returns UserPublic


def _login(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    data = {"username": email, "password": password}
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data)
    resp.raise_for_status()
    return resp.json()["access_token"]  # Token schema


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # returns ItemPublic


def _read_item(token: str, item_id: str) -> requests.Response:
    """Attempt to read an item with the supplied token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def _random_email() -> str:
    return f"{uuid.uuid4().hex}@example.com"


def _random_password() -> str:
    # password must be at least 8 characters per schema
    return f"Pass{uuid.uuid4().hex[:12]}"


@pytest.mark.integration
def test_read_item_permission_denied():
    """
    Register two users, create an item with the first, then try to read it with the second.
    Verify that the API returns a 400 status and a detail message indicating insufficient permissions.
    """
    # ---- User 1 -----------------------------------------------------------
    email1 = _random_email()
    password1 = _random_password()
    _register_user(email1, password1, full_name="User One")
    token1 = _login(email1, password1)

    # ---- Create an item with User 1 ---------------------------------------
    item = _create_item(token1, title="Test Item", description="Owned by user 1")
    item_id = item["id"]

    # ---- User 2 -----------------------------------------------------------
    email2 = _random_email()
    password2 = _random_password()
    _register_user(email2, password2, full_name="User Two")
    token2 = _login(email2, password2)

    # ---- Attempt to read the item with User 2 ----------------------------
    resp = _read_item(token2, item_id)

    # ---- Planned assertions ------------------------------------------------
    assert resp.status_code == 400, "Expected status code 400 for insufficient permissions"
    json_body = resp.json()
    assert json_body.get("detail") == "Not enough permissions", (
        "Expected detail field to indicate insufficient permissions"
    )
