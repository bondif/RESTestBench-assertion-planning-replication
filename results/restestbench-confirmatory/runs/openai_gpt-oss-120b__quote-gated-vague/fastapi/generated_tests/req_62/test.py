import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_user_null_password():
    """
    User registration should reject a null password.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "nullpassword@example.com",
        "password": None,          # Explicitly null password
        "full_name": "Null Password Test"
    }

    response = requests.post(url, json=payload)

    # The registration endpoint is expected to reject a null password.
    # According to the API, a validation error results in a 422 status code.
    assert response.status_code == 422
