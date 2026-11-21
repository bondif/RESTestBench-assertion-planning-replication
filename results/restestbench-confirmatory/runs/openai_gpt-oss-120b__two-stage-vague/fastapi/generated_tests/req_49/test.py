import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_full_name_exceeds_maximum_length():
    """
    Verify that registering a user with a `full_name` of exactly 256 characters
    is rejected with a 422 Unprocessable Entity response.
    """
    signup_url = f"{BASE_URL}/api/v1/users/signup"

    payload = {
        "email": "test@example.com",
        "password": "Password123",          # meets the 8‑40 character requirement
        "full_name": "a" * 256              # exactly 256 characters, exceeding the max of 255
    }

    response = requests.post(signup_url, json=payload)

    # The API should reject the request with a validation error (422)
    assert response.status_code == 422
