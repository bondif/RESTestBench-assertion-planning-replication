import pytest
import requests
import string
import random

BASE_URL = "http://localhost:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"
EXPECTED_STATUS = 400
EXPECTED_DETAIL = "The user with this email already exists in the system"


def random_string(length: int = 12) -> str:
    """Generate a random alphanumeric string."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


def test_register_duplicate_superuser():
    """
    Attempt to register a user using the existing superuser email
    'admin@example.com' and verify that the API returns a 400 status
    with the expected error detail.
    """
    payload = {
        "email": "admin@example.com",
        "password": random_string(12),
        "full_name": random_string(8),
    }

    response = requests.post(SIGNUP_ENDPOINT, json=payload)

    # Planned assertions
    assert response.status_code == EXPECTED_STATUS
    json_body = response.json()
    assert json_body.get("detail") == EXPECTED_DETAIL
