import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_user_can_update_own_profile():
    # ---------- Arrange ----------
    # 1. Create a new user via the public signup endpoint
    password = "TestPass123!"  # meets the 8‑40 char requirement
    original_email = f"{uuid.uuid4()}@example.com"
    signup_payload = {
        "email": original_email,
        "password": password,
        "full_name": "Original Name",
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, "User signup should succeed"

    # 2. Obtain an access token for the newly created user
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": original_email,
            "password": password,
        },
    )
    assert token_resp.status_code == 200, "Login should succeed"
    token = token_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Prepare update payload with the required full name and a new random email
    new_email = f"{uuid.uuid4()}@example.com"
    update_payload = {
        "full_name": "Updated Name",
        "email": new_email,
    }

    # ---------- Act ----------
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=auth_headers,
    )

    # ---------- Assert ----------
    # The API should respond with 200 and reflect the updated fields
    assert update_resp.status_code == 200, "Profile update should succeed"
    data = update_resp.json()
    assert data.get("full_name") == "Updated Name", "Full name should be updated"
    assert data.get("email") == new_email, "Email should be updated to the new random value"
