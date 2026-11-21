import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_reset_password_invalid_length():
    """
    Attempt to reset password with a token and a new password that is too short.
    The API should respond with HTTP 422 (validation error).
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "fake-token",
        "new_password": "1234567",  # 7 characters, below the required minimum of 8
    }

    response = requests.post(url, json=payload)

    # The only required assertion per the specification
    assert response.status_code == 422
