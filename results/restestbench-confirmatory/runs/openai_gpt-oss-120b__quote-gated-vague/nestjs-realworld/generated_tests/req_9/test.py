import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"
CREATE_USER_ENDPOINT = f"{BASE_URL}/users"


def _new_user_payload():
    """Generate a payload with a unique username and email."""
    unique_id = uuid.uuid4().hex
    return {
        "user": {
            "username": f"user_{unique_id}",
            "email": f"{unique_id}@example.com",
            "password": "Password123!"
        }
    }


def test_user_creation_rejects_duplicate_username_or_email():
    """
    Verify that creating a user with a username or email that already exists
    is rejected by the API.
    """
    payload = _new_user_payload()

    # First creation should succeed (pre‑condition for the duplicate test).
    first_resp = requests.post(CREATE_USER_ENDPOINT, json=payload)
    assert first_resp.status_code == 201, "Initial user creation must succeed"

    # Attempt to create the same user again – should be rejected.
    duplicate_resp = requests.post(CREATE_USER_ENDPOINT, json=payload)
    assert duplicate_resp.status_code == 422, (
        "Creating a user with a duplicate username or email must be rejected"
    )
