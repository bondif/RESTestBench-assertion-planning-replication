import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_admin_delete_nonexistent_user():
    # --- Step 1: Obtain admin access token ---
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    # Planned assertion: successful token acquisition
    assert token_resp.status_code == 200, "Admin login should succeed"
    token_json = token_resp.json()
    assert "access_token" in token_json, "Response must contain an access_token"
    access_token = token_json["access_token"]

    # --- Step 2: Attempt to delete a non‑existing user ---
    non_existing_user_id = str(uuid.uuid4())
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{non_existing_user_id}",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    # Planned assertion: deletion is rejected (non‑200 status)
    assert delete_resp.status_code != 200, (
        f"Deleting a non‑existent user should not succeed, got {delete_resp.status_code}"
    )
