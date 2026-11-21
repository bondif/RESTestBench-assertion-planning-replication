import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_password_update_rejects_short_new_password():
    # ---------- Arrange ----------
    # 1. Create a new user (signup)
    email = f"user-{uuid.uuid4()}@example.com"
    original_password = "ValidPass123"  # meets min length (>=8)
    signup_payload = {
        "email": email,
        "password": original_password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, "User signup should succeed"

    # 2. Obtain an access token via login
    login_payload = {
        "username": email,
        "password": original_password,
        # grant_type defaults to "password" per spec; omit optional fields
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,  # form‑encoded as required
    )
    assert login_resp.status_code == 200, "Login should succeed"
    token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Prepare password update payload with a 7‑character new password
    short_new_password = "short7"  # exactly 7 characters
    update_payload = {
        "current_password": original_password,
        "new_password": short_new_password,
    }

    # ---------- Act ----------
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=update_payload,
        headers=auth_headers,
    )

    # ---------- Assert ----------
    # The API must reject a new_password shorter than 8 characters.
    assert update_resp.status_code == 422, (
        "Password update should be rejected with a 422 validation error "
        "when new_password is shorter than 8 characters"
    )
