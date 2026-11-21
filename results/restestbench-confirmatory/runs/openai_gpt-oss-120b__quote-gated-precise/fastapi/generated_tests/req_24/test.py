import uuid
import random
import string

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_password(length: int = 12) -> str:
    chars = string.ascii_letters + string.digits + string.punctuation
    return "".join(random.choice(chars) for _ in range(length))


def test_register_login_and_get_user():
    # Generate random credentials
    email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    password = _random_password()

    # 1. Register the user
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    register_resp.raise_for_status()
    user_data = register_resp.json()
    user_id = user_data["id"]

    # 2. Authenticate to obtain an access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    token_resp.raise_for_status()
    token = token_resp.json()["access_token"]

    # 3. Retrieve the created user by ID using the token
    headers = {"Authorization": f"Bearer {token}"}
    get_user_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
    )
    get_user_resp.raise_for_status()
    # The response is parsed to ensure the request succeeded
    _ = get_user_resp.json()
