import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"


def test_register_existing_email_is_rejected():
    """
    Register a user, then attempt to register another user with the same email.
    The second registration should be rejected (i.e., not return a 200 OK response).
    """
    # Create a unique email for this test run
    email = f"test-{uuid.uuid4()}@example.com"
    payload = {
        "email": email,
        "password": "StrongPass123!",
        "full_name": "Test User",
    }

    # First registration (ignore its outcome; we only need the email to exist)
    requests.post(SIGNUP_ENDPOINT, json=payload)

    # Second registration with the same email
    second_response = requests.post(SIGNUP_ENDPOINT, json=payload)

    # The API should reject the duplicate registration.
    assert second_response.status_code != 200
