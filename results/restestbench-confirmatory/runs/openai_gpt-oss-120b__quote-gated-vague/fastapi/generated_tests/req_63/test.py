import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> None:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login(email: str, password: str) -> str:
    """Obtain an access token using the password‑grant flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


def test_create_item_with_null_title_is_rejected():
    """
    Item creation should reject a null title.
    The test sets the title to null and expects the operation to be rejected.
    """
    # Arrange – create a user and obtain an auth token
    email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    _register_user(email, password)
    token = _login(email, password)
    headers = {"Authorization": f"Bearer {token}"}

    # Act – attempt to create an item with a null title
    payload = {"title": None, "description": "some description"}
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers=headers,
    )

    # Assert – the request must be rejected (validation error)
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
