import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str) -> None:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    # The signup endpoint should succeed (200). If it does not, the test cannot continue.
    assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"


def _login(email: str, password: str) -> str:
    """Obtain an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access token returned"
    return token


def test_update_nonexistent_item_fails():
    """
    Confirm updating a not existing item fails with an item‑not‑found error.
    """
    # 1. Create a temporary user and obtain an auth token.
    test_email = f"test-{uuid.uuid4()}@example.com"
    test_password = "StrongPass123!"
    _signup_user(test_email, test_password)
    token = _login(test_email, test_password)

    # 2. Choose a UUID that is extremely unlikely to exist.
    nonexistent_item_id = str(uuid.uuid4())

    # 3. Attempt to update the nonexistent item.
    update_payload = {"title": "Updated title", "description": "Updated description"}
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{nonexistent_item_id}",
        json=update_payload,
        headers=headers,
    )

    # 4. The API should indicate that the item was not found.
    # The OpenAPI spec does not list a 404 response, but the requirement
    # explicitly states an “item‑not‑found” error, which is typically a 404.
    assert resp.status_code == 404, f"Expected 404, got {resp.status_code}: {resp.text}"
