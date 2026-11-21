import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_update_user_profile():
    # ---------- Register a new normal user ----------
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    random_email = f"user_{uuid.uuid4()}@example.com"
    password = "Password123!"  # meets the password constraints
    signup_payload = {
        "email": random_email,
        "password": password,
        "full_name": "Test User",
    }

    # The API expects JSON for the signup endpoint
    signup_response = requests.post(signup_url, json=signup_payload)
    # No explicit assertions are made per the empty `planned_assertions` list

    # ---------- Obtain an access token ----------
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "grant_type": "password",
        "username": random_email,
        "password": password,
        "scope": "",
    }

    token_response = requests.post(token_url, data=token_payload)
    token_data = token_response.json()
    access_token = token_data.get("access_token")

    # ---------- Update the authenticated user's profile ----------
    update_url = f"{BASE_URL}/api/v1/users/me"
    new_email = f"user_{uuid.uuid4()}@example.com"
    update_payload = {
        "email": new_email,
        "full_name": "Updated Name",
    }

    headers = {"Authorization": f"Bearer {access_token}"}
    update_response = requests.patch(update_url, json=update_payload, headers=headers)

    # No assertions about status code or response body are added,
    # as the `planned_assertions` list is empty.
