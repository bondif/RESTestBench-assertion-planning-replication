import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> None:
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": email,
        "password": password,
    }
    # The endpoint does not require authentication.
    requests.post(url, json=payload)


def _login(email: str, password: str) -> str:
    """Obtain an access token using the password‑grant flow."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(url, data=data)
    return resp.json()["access_token"]


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create an item and return the JSON response."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(url, json=payload, headers=headers)
    return resp.json()


def _get_item(token: str, item_id: str) -> dict:
    """Retrieve an item by its UUID."""
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers)
    return resp.json()


def test_create_and_retrieve_item():
    # 1. Register a unique user.
    unique_email = f"test_user_{uuid.uuid4()}@example.com"
    password = "StrongPass123"
    _register_user(unique_email, password)

    # 2. Log in to obtain an access token.
    token = _login(unique_email, password)

    # 3. Create an item.
    created = _create_item(token, title="Test Item", description="A test description")
    item_id = created["id"]

    # 4. Retrieve the same item.
    retrieved = _get_item(token, item_id)

    # No explicit assertions are made, as the `planned_assertions` list is empty.
    # The test simply exercises the create and read item endpoints.
