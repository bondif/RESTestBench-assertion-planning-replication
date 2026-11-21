import pytest
import requests

BASE_URL = "http://localhost:8000"
SIGNUP_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"


def test_signup_null_email():
    """
    Verify that registering a user with a null email is rejected
    with a 422 Validation Error response.
    """
    payload = {
        "email": None,               # Null email should trigger validation error
        "password": "ValidPass123!", # Valid password to isolate the email check
        # "full_name" is optional and omitted
    }

    response = requests.post(SIGNUP_ENDPOINT, json=payload)

    # The API is expected to respond with HTTP 422 for validation failures
    assert response.status_code == 422
