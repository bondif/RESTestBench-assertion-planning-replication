import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_with_null_password_returns_422():
    """
    Attempt to register a new user with a null password.
    Expect a 422 Validation Error response.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test62@example.com",
        "password": None,          # null password should trigger validation error
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload)

    assert response.status_code == 422
