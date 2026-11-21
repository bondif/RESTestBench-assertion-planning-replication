import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_invalid_email():
    """
    Ensure that registering a user with an invalid email format is rejected
    with a 422 Validation Error.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "not-an-email",   # invalid email format
        "password": "Password123!"  # meets password requirements
        # "full_name" is optional and omitted
    }

    response = requests.post(url, json=payload)

    # The API should respond with HTTP 422 for validation errors
    assert response.status_code == 422
