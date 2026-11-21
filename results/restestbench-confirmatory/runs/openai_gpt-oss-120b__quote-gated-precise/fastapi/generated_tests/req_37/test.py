import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_update_nonexistent_user():
    # --- Step 1: Authenticate as superuser to obtain an access token ---
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_data)
    # Minimal structural check: the response must contain an access token
    login_json = login_resp.json()
    assert "access_token" in login_json
    access_token = login_json["access_token"]

    # --- Step 2: Attempt to update a non‑existent user ---
    non_existent_user_id = str(uuid.uuid4())
    update_url = f"{BASE_URL}/api/v1/users/{non_existent_user_id}"
    update_payload = {"full_name": "Updated_full_name"}
    headers = {"Authorization": f"Bearer {access_token}"}

    update_resp = requests.patch(update_url, json=update_payload, headers=headers)

    # No further assertions are made because the planned_assertions list is empty.
    # The test simply exercises the endpoint with the required authentication and payload.
