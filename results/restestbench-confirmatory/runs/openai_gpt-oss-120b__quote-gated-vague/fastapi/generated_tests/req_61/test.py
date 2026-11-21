import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_user_null_email():
    """
    User registration should reject a null email.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": None,          # null email per the test requirement
        "password": "StrongPass123!",  # valid password meeting schema constraints
        # "full_name" is optional; omitted here
    }

    response = requests.post(url, json=payload)

    # The API is expected to reject the request with a validation error (422)
    assert response.status_code == 422
