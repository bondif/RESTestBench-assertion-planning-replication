import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_user_with_short_password():
    """
    Exercise the user registration endpoint with a password that is shorter than the
    minimum length required by the schema (7 characters instead of the required 8).
    The test does not assert on the response content because the planned_assertions
    list is empty; it simply ensures the request can be made without error.
    """
    payload = {
        "email": "test47@example.com",
        "password": "1234567",  # exactly 7 characters, below the 8‑character minimum
        "full_name": "Test User",
    }

    # Perform the request
    response = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)

    # No assertions are made here because the planned_assertions list is empty.
    # The test will pass as long as the request completes without raising an exception.
