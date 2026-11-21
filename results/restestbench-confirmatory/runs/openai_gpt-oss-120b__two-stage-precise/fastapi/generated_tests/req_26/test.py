import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def get_superuser_token():
    """Obtain an access token for the superuser."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The endpoint expects form‑encoded data
    resp = requests.post(url, data=payload)
    assert resp.status_code == 200, "Failed to obtain superuser token"
    token_data = resp.json()
    assert "access_token" in token_data, "Token response missing 'access_token'"
    return token_data["access_token"]


def create_user(token: str, email: str, password: str):
    """Create a user using the superuser token."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload, headers=headers)


def test_duplicate_user_creation():
    # 1. Authenticate as superuser
    token = get_superuser_token()

    # 2. Generate a unique email for the new user
    unique_email = f"user-{uuid.uuid4()}@example.com"
    user_password = "StrongPass123!"

    # 3. Create the user for the first time
    first_resp = create_user(token, unique_email, user_password)
    assert first_resp.status_code == 200, "Initial user creation should succeed"

    # 4. Attempt to create the same user again (duplicate)
    duplicate_resp = create_user(token, unique_email, user_password)

    # Planned assertions
    # - The API should return HTTP 400 for the duplicate creation attempt
    assert duplicate_resp.status_code == 400, "Duplicate user creation did not return 400"

    # - The response body must not contain an '_id' field
    try:
        body = duplicate_resp.json()
    except ValueError:
        body = {}
    assert "_id" not in body, "Response body unexpectedly contains '_id'"
