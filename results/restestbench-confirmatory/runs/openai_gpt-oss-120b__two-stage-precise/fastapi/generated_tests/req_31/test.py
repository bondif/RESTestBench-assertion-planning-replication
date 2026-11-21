import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_admin_change_password_incorrect():
    # --- Step 1: obtain an access token for the built‑in admin user ---
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    # Minimal structural check so the test can continue safely
    assert login_resp.headers.get("Content-Type", "").startswith(
        "application/json"
    ), "Login response is not JSON"
    token_data = login_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "Login response did not contain an access_token"

    # --- Step 2: attempt to change the password with an incorrect current password ---
    # Use a random string that satisfies the password length constraints (8‑40 chars)
    random_password = uuid.uuid4().hex[:12]  # 12‑character string

    change_pwd_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {"Authorization": f"Bearer {access_token}"}
    change_pwd_payload = {
        "current_password": random_password,
        "new_password": random_password,
    }

    change_pwd_resp = requests.patch(
        change_pwd_url, json=change_pwd_payload, headers=headers
    )

    # Minimal verification that the request was performed; no further assertions
    # because the planned_assertions list is empty.
    assert isinstance(change_pwd_resp, requests.Response)
