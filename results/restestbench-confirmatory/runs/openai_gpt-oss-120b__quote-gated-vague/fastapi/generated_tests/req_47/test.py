import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture
def unique_email():
    """Generate a unique email address for each test run."""
    return f"test-{uuid.uuid4()}@example.com"


def test_register_user_rejects_7_char_password(unique_email):
    """
    Verify that user registration rejects a password that is exactly 7 characters long.
    The API should respond with a validation error (HTTP 422).
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": unique_email,
        "password": "1234567",  # 7 characters, below the required minimum of 8
        # "full_name" is optional; omitted intentionally
    }

    response = requests.post(url, json=payload)

    # The requirement states that such a password must be rejected.
    # The OpenAPI spec defines a 422 response for validation errors.
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
