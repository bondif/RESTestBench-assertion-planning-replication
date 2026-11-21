import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_null_email_returns_422():
    """
    Attempt to register a new user with a null email.
    Expect a 422 Validation Error response.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": None,               # null email
        "password": "validpass123",  # valid password
        "full_name": "Test User"     # valid full name
    }

    response = requests.post(url, json=payload)

    # Planned assertion: the API should reject the request with a 422 status code.
    assert response.status_code == 422
