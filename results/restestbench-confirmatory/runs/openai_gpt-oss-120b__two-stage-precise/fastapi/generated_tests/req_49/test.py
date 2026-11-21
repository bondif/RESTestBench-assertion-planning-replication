import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_full_name_too_long():
    """
    Attempt to register a new user with a full_name that exceeds the allowed length.
    The API should respond with HTTP 422 (validation error).
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": "a" * 256,  # exactly 256 characters, exceeding the max of 255
    }

    response = requests.post(url, json=payload)

    # The only required assertion per the specification
    assert response.status_code == 422
