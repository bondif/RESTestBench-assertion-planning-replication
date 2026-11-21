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
    # The signup endpoint should succeed (200). If it fails, the test cannot continue.
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login(email: str, password: str) -> str:
    """Obtain an OAuth2 access token for the given user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert token, "Login response missing access_token"
    return token


@pytest.fixture(scope="module")
def auth_headers() -> dict:
    """Create a fresh user, log in, and provide Authorization headers for the tests."""
    # Use a random email to avoid collisions with existing data.
    unique_email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    _register_user(unique_email, password)
    token = _login(unique_email, password)
    return {"Authorization": f"Bearer {token}"}


def test_create_item_title_validation(auth_headers):
    """
    Verify that the Item creation endpoint enforces the 'title' field:
    1. Sending a null title must return HTTP 422.
    2. Sending a valid non‑null, non‑empty title must return HTTP 200.
    """
    # 1. Null title – expect validation error (422)
    null_title_payload = {"title": None, "description": "Should be rejected"}
    resp_null = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=null_title_payload,
        headers=auth_headers,
    )
    assert resp_null.status_code == 422, (
        f"Expected 422 for null title, got {resp_null.status_code}: {resp_null.text}"
    )

    # 2. Valid title – expect success (200)
    valid_title = "A valid item title"
    valid_payload = {"title": valid_title, "description": "A proper description"}
    resp_valid = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=valid_payload,
        headers=auth_headers,
    )
    assert resp_valid.status_code == 200, (
        f"Expected 200 for valid title, got {resp_valid.status_code}: {resp_valid.text}"
    )
    json_resp = resp_valid.json()
    # Ensure the returned item reflects the title we sent.
    assert json_resp.get("title") == valid_title, "Returned item title does not match input"
