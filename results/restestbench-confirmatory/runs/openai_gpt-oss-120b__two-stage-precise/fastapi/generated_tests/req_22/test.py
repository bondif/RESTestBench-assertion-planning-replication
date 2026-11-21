import uuid
import random
import string

import requests


BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    """Generate a random email address."""
    unique = uuid.uuid4().hex[:8]
    return f"user_{unique}@example.com"


def _random_password(length: int = 12) -> str:
    """Generate a random password consisting of letters and digits."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


def test_create_user_as_superuser():
    """
    Authenticate with the default superuser credentials, then create a new user.
    The test exercises the login and user‑creation endpoints without making
    any assertions about the response content (as no planned assertions are
    provided).
    """

    # 1. Obtain an access token using the superuser credentials.
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_payload)
    # Structural precondition: the response must contain JSON with an access token.
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert isinstance(access_token, str) and access_token, "Access token missing"

    # 2. Create a new user with a random email and password.
    create_user_url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {access_token}"}
    new_email = _random_email()
    new_password = _random_password()
    user_payload = {
        "email": new_email,
        "password": new_password,
    }
    create_response = requests.post(create_user_url, json=user_payload, headers=headers)

    # No further assertions are made because the planned_assertions list is empty.
    # The test will pass as long as the request completes without raising an exception.
