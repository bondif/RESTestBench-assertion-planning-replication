import uuid
import random
import string

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_string(length: int = 12) -> str:
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def test_user_registration_and_login():
    # Generate random user data
    email = f"{uuid.uuid4()}@example.com"
    password = _random_string(12)  # ensure length >= 8
    full_name = f"{_random_string(6)} {_random_string(8)}"

    # Register the user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    register_response = requests.post(register_url, json=register_payload)

    # Attempt to log in with the newly created credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": email,
        "password": password,
    }
    login_response = requests.post(login_url, data=login_payload)

    # The test does not assert on response contents per the provided `planned_assertions`.
    # It simply exercises the registration and login endpoints.
    # If any request raises an exception, the test will fail.
    # Otherwise, the test passes.
