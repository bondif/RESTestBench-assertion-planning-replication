import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_admin_cannot_update_nonexistent_user():
    """
    1. Obtain an access token for the admin user.
    2. Attempt to PATCH a user that does not exist (random UUID) using the
       UserUpdate schema.
    3. Verify that the response is a 422 Validation Error.
    """

    # ----------------------------------------------------------------------
    # Step 1: Login as admin to obtain an access token
    # ----------------------------------------------------------------------
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
        # grant_type defaults to "password" per the spec; omit to use default
    }
    token_resp = requests.post(token_url, data=login_payload)

    # Expected behavior: successful authentication (200) and an access token present
    assert token_resp.status_code == 200, f"Unexpected status {token_resp.status_code}"
    token_json = token_resp.json()
    assert "access_token" in token_json, "access_token missing in login response"
    access_token = token_json["access_token"]

    # ----------------------------------------------------------------------
    # Step 2: Prepare a random UUID that does not correspond to any existing user
    # ----------------------------------------------------------------------
    random_user_id = str(uuid.uuid4())

    # Build a minimal but valid UserUpdate payload (all fields are optional)
    update_payload = {
        "full_name": "Test Admin Update"
    }

    # ----------------------------------------------------------------------
    # Step 3: Attempt to PATCH the nonexistent user
    # ----------------------------------------------------------------------
    patch_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    patch_resp = requests.patch(patch_url, json=update_payload, headers=headers)

    # Expected behavior: the API returns a 422 Validation Error
    assert patch_resp.status_code == 422, (
        f"Expected 422 Validation Error, got {patch_resp.status_code}"
    )
    # Optional: verify the response shape contains a 'detail' field per the spec
    resp_json = patch_resp.json()
    assert "detail" in resp_json, "Validation error response missing 'detail' field"
