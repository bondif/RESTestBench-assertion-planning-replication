import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_read_me_profile_matches_registered_email_and_flags():
    # ---------- Arrange ----------
    # Create a unique user via the public signup endpoint
    email = f"user-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, "User registration failed"

    # Obtain an access token using the login endpoint
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert token_resp.status_code == 200, "Login failed"
    token_data = token_resp.json()
    access_token = token_data["access_token"]

    # ---------- Act ----------
    # Call the read‑me endpoint with the obtained token
    headers = {"Authorization": f"Bearer {access_token}"}
    me_resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)

    # ---------- Assert ----------
    # Basic response sanity
    assert me_resp.status_code == 200, "Read‑me endpoint did not return 200"

    profile = me_resp.json()

    # The returned profile matches the registered email.
    assert profile.get("email") == email

    # The returned profile is active.
    # The field may be omitted (default true), so treat missing as true.
    assert profile.get("is_active", True) is True

    # The returned profile is not a superuser.
    # The field may be omitted (default false), so treat missing as false.
    assert profile.get("is_superuser", False) is False
