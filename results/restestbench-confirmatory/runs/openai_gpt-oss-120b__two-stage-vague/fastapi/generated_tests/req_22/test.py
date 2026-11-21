import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_superuser_token():
    """Obtain an access token for the superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The endpoint expects form‑encoded data
    response = requests.post(login_url, data=payload)
    response.raise_for_status()
    return response.json()["access_token"]


def test_superuser_can_create_user():
    """Exercise the creation of a new user as a superuser."""
    token = get_superuser_token()

    create_user_url = f"{BASE_URL}/api/v1/users/"
    new_user_email = f"user-{uuid.uuid4()}@example.com"
    new_user_payload = {
        "email": new_user_email,
        "password": "StrongPass123!",
        "full_name": "Test User",
    }
    headers = {"Authorization": f"Bearer {token}"}

    # Perform the request; any HTTP error will raise an exception and fail the test.
    response = requests.post(create_user_url, json=new_user_payload, headers=headers)
    response.raise_for_status()

    # No explicit assertions are made because the planned_assertions list is empty.
    # The test will pass if the request completes without raising an exception.
