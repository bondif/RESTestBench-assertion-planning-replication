import uuid
import string
import random
import requests
import pytest

BASE_URL = "http://localhost:8000"


def random_email() -> str:
    return f"user_{uuid.uuid4().hex[:8]}@example.com"


def random_password() -> str:
    return "a" * 8


def test_normal_user_cannot_create_user():
    # Step 1: Register a new normal user
    email = random_email()
    password = random_password()
    register_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # Step 2: Obtain an access token for the newly registered user
    login_payload = {
        "username": email,
        "password": password
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["access_token"]

    # Step 3: Attempt to create a new user using the normal user's access token
    new_email = random_email()
    new_password = random_password()
    create_payload = {
        "email": new_email,
        "password": new_password
    }
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=create_payload,
        headers=headers
    )
    assert create_resp.status_code == 403, f"Expected 403, got {create_resp.status_code}: {create_resp.text}"
