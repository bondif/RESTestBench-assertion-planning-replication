import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_admin_update_random_user_fails():
    # --- Step 1: obtain an access token for the admin user -----------------
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password",  # matches the schema's allowed pattern
    }
    login_resp = requests.post(login_url, data=login_data)
    # structural precondition: login request succeeded and returned a token
    assert login_resp.status_code == 200
    token = login_resp.json().get("access_token")
    assert isinstance(token, str) and token

    # --- Step 2: attempt to update a user with a random UUID ---------------
    random_user_id = str(uuid.uuid4())  # random UUID as required
    update_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    # empty payload is valid per the UserUpdate schema (all fields optional)
    update_resp = requests.patch(update_url, json={}, headers=headers)

    # The update operation is expected to fail (i.e., not return a 200 success)
    assert update_resp.status_code != 200
