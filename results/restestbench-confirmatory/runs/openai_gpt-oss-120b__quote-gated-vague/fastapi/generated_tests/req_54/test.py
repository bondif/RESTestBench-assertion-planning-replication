import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User"):
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    # The signup endpoint should succeed (200) for a fresh email.
    assert resp.status_code == 200, f"User registration failed: {resp.text}"
    return resp.json()


def _login(email: str, password: str) -> str:
    """Obtain an access token using the password‑grant flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access token returned"
    return token


def test_create_item_title_too_long():
    """
    Item creation must reject titles longer than 255 characters.
    Verify the rejection using a title of exactly 256 characters.
    """
    # 1. Register a fresh user
    unique_email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    _register_user(email=unique_email, password=password)

    # 2. Log in to obtain a JWT
    access_token = _login(email=unique_email, password=password)

    # 3. Attempt to create an item with a 256‑character title
    long_title = "a" * 256  # exactly 256 characters
    headers = {"Authorization": f"Bearer {access_token}"}
    payload = {"title": long_title}

    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)

    # 4. The API should reject the request with a 422 Validation Error
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
