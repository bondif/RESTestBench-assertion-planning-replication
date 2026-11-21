import uuid
import random
import string

import requests


BASE_URL = "http://localhost:8000"


def _random_string(length: int = 12) -> str:
    """Generate a random alphanumeric string."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


def test_create_user_as_superuser():
    # 1. Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_payload)
    token_data = login_response.json()
    access_token = token_data.get("access_token")

    # 2. Prepare a new random user
    random_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    random_password = _random_string()

    # 3. Create the new user using the superuser token
    create_user_url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {access_token}"}
    user_payload = {
        "email": random_email,
        "password": random_password,
    }
    create_response = requests.post(create_user_url, json=user_payload, headers=headers)

    # The test exercises the endpoint; no explicit assertions are made
    # because the planned_assertions list is empty.
