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
    resp.raise_for_status()
    return resp.json()


def _login(email: str, password: str) -> str:
    """Obtain an OAuth2 access token."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


@pytest.mark.parametrize(
    "description_length",
    [256],
)
def test_create_item_rejects_description_of_exact_256_chars(description_length):
    """
    Item creation should reject description with exact 256 characters.
    The API defines a maxLength of 255 for the description field,
    so a 256‑character string must result in a validation error (HTTP 422).
    """
    # ----- Arrange ---------------------------------------------------------
    # Create a unique user for the test run
    email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"  # meets the password policy (8‑40 chars)
    _register_user(email, password)

    # Authenticate and obtain a bearer token
    token = _login(email, password)
    headers = {"Authorization": f"Bearer {token}"}

    # Build the payload with a description exactly `description_length` chars long
    payload = {
        "title": "Test Item",
        "description": "a" * description_length,
    }

    # ----- Act -------------------------------------------------------------
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)

    # ----- Assert ----------------------------------------------------------
    # The requirement states the request must be rejected.
    # According to the OpenAPI spec, validation errors are reported with 422.
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
