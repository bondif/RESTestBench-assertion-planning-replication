import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_registered_user_can_delete_own_account():
    # ---------- Register a new user ----------
    email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123"
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    # precondition: registration succeeded
    assert signup_resp.status_code == 200

    # ---------- Log in to obtain an access token ----------
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password,
            "grant_type": "password",
        },
    )
    # precondition: login succeeded and token is present
    assert token_resp.status_code == 200
    token_data = token_resp.json()
    assert "access_token" in token_data
    access_token = token_data["access_token"]

    # ---------- Delete the user's own account ----------
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    # Assertion: the deletion operation completes successfully
    assert delete_resp.status_code == 200
    delete_json = delete_resp.json()
    assert "message" in delete_json
