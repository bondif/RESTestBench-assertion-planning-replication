import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> requests.Response:
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload)


def _login(email: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {"username": email, "password": password}
    resp = requests.post(url, data=data)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access token returned"
    return token


@pytest.mark.parametrize("title_length", [256])
def test_create_item_title_too_long(title_length):
    """
    Creating an item with a title longer than 255 characters must be rejected
    with a 422 Validation Error.
    """
    # --- Arrange ------------------------------------------------------------
    # 1. Create a unique user for the test run
    email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123"

    signup_resp = _register_user(email, password)
    assert signup_resp.status_code == 200, f"User registration failed: {signup_resp.text}"

    # 2. Log in to obtain a JWT token
    token = _login(email, password)
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Build the item payload with an over‑long title
    overlong_title = "a" * title_length
    item_payload = {"title": overlong_title}

    # --- Act ----------------------------------------------------------------
    create_url = f"{BASE_URL}/api/v1/items/"
    resp = requests.post(create_url, json=item_payload, headers=headers)

    # --- Assert -------------------------------------------------------------
    # Expected behavior per the specification and planned assertions
    assert resp.status_code == 422, (
        f"Expected 422 Validation Error for title length {title_length}, "
        f"got {resp.status_code}: {resp.text}"
    )
