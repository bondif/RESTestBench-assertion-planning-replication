import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_full_name_exceeds_max_length():
    """
    Attempt to register a new user with a full_name that is exactly 256 characters long.
    The API should reject the request with a 422 Validation Error.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": "a" * 256,  # exactly 256 characters
    }

    response = requests.post(url, json=payload)

    # The response status should be 422 (validation error).
    assert response.status_code == 422
