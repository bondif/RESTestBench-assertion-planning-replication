import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_reset_password_short_new_password():
    """
    POST /api/v1/reset-password/ with a new_password of 7 characters
    should return a 422 validation error.
    """
    payload = {
        "token": "dummy-token",
        "new_password": "short7a"  # exactly 7 characters
    }

    response = requests.post(f"{BASE_URL}/api/v1/reset-password/", json=payload)

    assert response.status_code == 422
