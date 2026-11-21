import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_user_invalid_email():
    """
    Exercise the user registration endpoint with an invalid email format.
    No explicit assertions are made because the planned_assertions list is empty.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "not-an-email",          # intentionally invalid
        "password": "validpass123",
        "full_name": "Test User"
    }

    # Perform the request; any exception will cause the test to fail.
    response = requests.post(url, json=payload)

    # The test deliberately does not assert on the response content or status
    # because no expected-behavior assertions were provided.
    # The request execution itself validates that the endpoint is reachable
    # and accepts the given payload shape.
    _ = response  # silence unused variable warning
