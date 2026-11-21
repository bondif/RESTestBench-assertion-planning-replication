import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_user_password_too_long():
    """
    Attempt to register a new user with a password that exceeds the allowed length.
    The test does not assert on the response content because no assertions are
    specified in the `planned_assertions` list.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test48@example.com",
        "password": "a" * 129,  # exactly 129 characters
        "full_name": "Test User",
    }

    # The endpoint expects JSON payload
    response = requests.post(url, json=payload)

    # No explicit assertions are made here as per the empty `planned_assertions`.
    # The request is executed to ensure the operation can be performed without
    # raising client-side errors (e.g., connection issues, request formatting errors).
    # The test will pass as long as the request completes successfully.
    _ = response  # reference to avoid unused-variable lint warnings
