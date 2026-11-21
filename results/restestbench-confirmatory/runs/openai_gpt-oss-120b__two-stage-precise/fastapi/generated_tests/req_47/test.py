import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_password_too_short():
    """
    Attempt to register a new user with a password that is too short.
    The API should respond with HTTP 422 (validation error).
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test47@example.com",
        "password": "1234567",  # 7 characters, below the required minimum of 8
        "full_name": "Test User",
    }

    response = requests.post(url, json=payload)

    # Expected outcome per the requirement
    assert response.status_code == 422
