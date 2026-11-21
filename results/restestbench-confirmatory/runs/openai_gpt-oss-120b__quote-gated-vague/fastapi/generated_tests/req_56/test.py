import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_reset_password_rejects_short_new_password():
    """
    Password reset should reject a new_password that is 7 characters long
    with a 422 validation error.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "dummy-token",          # any string token; format not validated here
        "new_password": "abcdefg"        # 7 characters, below the minLength of 8
    }

    response = requests.post(url, json=payload)

    # The API is expected to respond with a 422 status code for validation errors.
    assert response.status_code == 422
