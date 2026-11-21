import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_signup_with_null_email_returns_422():
    """
    Attempt to register a new user via POST /api/v1/users/signup with:
      - email: null
      - password: 'validpass123'
      - full_name: 'Test User'
    Verify that the response status code is 422 (validation error).
    """
    payload = {
        "email": None,          # null email
        "password": "validpass123",
        "full_name": "Test User"
    }

    response = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)

    # Expected behavior: validation error due to null email
    assert response.status_code == 422
