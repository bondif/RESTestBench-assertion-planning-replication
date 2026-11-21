import uuid
import string
import random

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_password(length: int = 12) -> str:
    chars = string.ascii_letters + string.digits + string.punctuation
    return "".join(random.choice(chars) for _ in range(length))


def test_update_user_by_admin():
    # 1. Register a new user (public signup)
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    random_email = f"test_{uuid.uuid4()}@example.com"
    random_password = _random_password()
    signup_payload = {
        "email": random_email,
        "password": random_password,
    }
    signup_resp = requests.post(signup_url, json=signup_payload, timeout=10)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    # Verify response structure
    assert isinstance(signup_data, dict)
    assert "id" in signup_data and isinstance(signup_data["id"], str)
    assert "email" in signup_data and signup_data["email"] == random_email
    user_id = signup_data["id"]

    # 2. Authenticate as superuser to obtain access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password",
    }
    token_resp = requests.post(token_url, data=token_payload, timeout=10)
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Update the registered user using admin token
    update_url = f"{BASE_URL}/api/v1/users/{user_id}"
    update_payload = {"full_name": "Updated_full_name"}
    update_resp = requests.patch(update_url, json=update_payload, headers=auth_headers, timeout=10)
    assert update_resp.status_code == 200, f"Update failed: {update_resp.text}"
    updated_data = update_resp.json()
    assert isinstance(updated_data, dict)
    assert "full_name" in updated_data
    assert updated_data["full_name"] == "Updated_full_name"

    # 4. Re-fetch the user to verify persistence
    get_resp = requests.get(update_url, headers=auth_headers, timeout=10)
    assert get_resp.status_code == 200, f"Get user failed: {get_resp.text}"
    get_data = get_resp.json()
    assert isinstance(get_data, dict)
    assert "full_name" in get_data
    assert get_data["full_name"] == "Updated_full_name"
