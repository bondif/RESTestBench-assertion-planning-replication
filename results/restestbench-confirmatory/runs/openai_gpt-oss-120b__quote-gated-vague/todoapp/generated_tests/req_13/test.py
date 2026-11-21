import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def generate_unique_email() -> str:
    """Create a unique email address for each test run."""
    unique_id = uuid.uuid4().hex
    return f"user_{unique_id}@example.com"


def test_register_user_success():
    """
    Register a user with valid credentials and verify that the operation succeeds.
    """
    register_url = f"{BASE_URL}/users/register"

    payload = {
        "email": generate_unique_email(),
        "password": "StrongP@ssw0rd!"
    }

    response = requests.post(register_url, json=payload)

    # Assertion based on the planned assertion: registration succeeds.
    assert response.status_code == 200
