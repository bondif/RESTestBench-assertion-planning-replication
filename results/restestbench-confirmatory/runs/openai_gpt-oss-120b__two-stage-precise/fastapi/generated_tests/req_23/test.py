import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_and_retrieve_user():
    # 1. Register a new normal user
    new_user_email = f"user_{uuid.uuid4().hex}@example.com"
    register_payload = {
        "email": new_user_email,
        "password": "StrongPass123!",
        "full_name": "Test User",
    }
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup", json=register_payload
    )
    # No assertions are made here; we just need the response data to continue.
    register_data = register_resp.json()
    user_id = register_data.get("id")

    # 2. Authenticate as the superuser to obtain an access token
    token_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token", data=token_payload
    )
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Retrieve the registered user by its ID using the superuser token
    _ = requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)

    # The test intentionally contains no assertions, as the planned_assertions list is empty.
