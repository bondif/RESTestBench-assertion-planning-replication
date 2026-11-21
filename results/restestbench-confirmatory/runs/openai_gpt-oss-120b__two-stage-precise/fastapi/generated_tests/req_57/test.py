import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_invalid_email_returns_422():
    """
    Attempt to register a new user with an invalid email format.
    Expect the API to respond with HTTP 422 (validation error).
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "not-an-email",      # invalid email format
        "password": "validpass123",   # meets password constraints
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload)

    # The only required assertion per the specification
    assert response.status_code == 422
