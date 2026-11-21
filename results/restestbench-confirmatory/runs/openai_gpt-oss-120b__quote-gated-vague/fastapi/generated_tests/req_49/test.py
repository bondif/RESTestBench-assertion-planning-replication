import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_full_name_exceeds_max_length():
    """
    User registration should reject a full_name with exactly 256 characters.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test@example.com",
        "password": "Password123",
        "full_name": "a" * 256,  # 256 characters, exceeding the 255 limit
    }

    response = requests.post(url, json=payload)

    # The API is expected to reject the request with a validation error (422)
    assert response.status_code == 422
