import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> dict:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    # Structural pre‑condition: the signup request must succeed before we can log in.
    assert resp.status_code == 200, f"Signup failed: {resp.status_code}"
    return resp.json()


def _login(email: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    # Structural pre‑condition: login must succeed to exercise the protected endpoint.
    assert resp.status_code == 200, f"Login failed: {resp.status_code}"
    token = resp.json().get("access_token")
    assert token, "No access token returned"
    return token


def test_update_nonexistent_item_returns_not_found():
    """
    Confirm that updating a non‑existent item fails with an item‑not‑found error
    (HTTP 404) as specified in the planned assertions.
    """
    # ----- Arrange -----------------------------------------------------------
    # 1. Register a fresh user (unique email to avoid collisions).
    email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"  # meets the password policy (min 8 chars)
    _register_user(email, password)

    # 2. Log in to obtain a bearer token.
    token = _login(email, password)

    # 3. Choose a UUID that is extremely unlikely to exist as an item ID.
    nonexistent_item_id = str(uuid.uuid4())

    # 4. Prepare a minimal valid update payload (ItemUpdate schema).
    update_payload = {"title": "Updated title"}

    # ----- Act ---------------------------------------------------------------
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{nonexistent_item_id}",
        json=update_payload,
        headers={"Authorization": f"Bearer {token}"},
    )

    # ----- Assert ------------------------------------------------------------
    # The API should indicate that the item was not found.
    assert resp.status_code == 404, f"Expected 404, got {resp.status_code}"
