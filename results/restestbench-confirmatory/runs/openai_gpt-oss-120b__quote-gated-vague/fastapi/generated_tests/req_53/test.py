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
        # full_name is optional; omit it
    }
    resp = requests.post(url, json=payload)
    # The signup endpoint should succeed (200). If it does not, the test cannot continue.
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login(email: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    resp = requests.post(url, data=data)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


def test_create_item_empty_title_is_rejected():
    """
    Item creation should reject an empty title (0 characters).
    The API is expected to respond with HTTP 422 (validation error).
    """
    # 1. Prepare a unique user
    unique_id = uuid.uuid4().hex
    email = f"test_user_{unique_id}@example.com"
    password = "StrongPass123!"

    # 2. Register and log in to obtain a token
    _register_user(email, password)
    token = _login(email, password)

    # 3. Attempt to create an item with an empty title
    create_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "title": "",  # empty title – should trigger validation error
        # description is optional; omit it
    }
    resp = requests.post(create_url, json=payload, headers=headers)

    # 4. Verify that the request is rejected as per the requirement
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
