import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login_as_superuser():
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


def _create_user(token: str, email: str, password: str):
    """Create a user via the public create‑user endpoint."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": email, "password": password}
    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()
    return response.json()


def _list_users(token: str):
    """Retrieve the list of all users."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()


def test_superuser_creates_two_users_and_lists_them():
    # Authenticate as superuser
    token = _login_as_superuser()

    # Create two distinct users
    user1_email = f"user1-{uuid.uuid4()}@example.com"
    user2_email = f"user2-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    user1 = _create_user(token, user1_email, password)
    user2 = _create_user(token, user2_email, password)

    # Store IDs and emails (not asserted, just kept for potential debugging)
    user1_id = user1.get("id")
    user2_id = user2.get("id")

    # Retrieve the list of all users
    users_list = _list_users(token)

    # The test does not contain explicit assertions because the
    # `planned_assertions` list is empty. The calls above will raise
    # exceptions on HTTP errors, causing the test to fail if something
    # goes wrong.
    # The variables `user1_id`, `user2_id`, `user1_email`, and `user2_email`
    # are retained to illustrate the intended flow.
