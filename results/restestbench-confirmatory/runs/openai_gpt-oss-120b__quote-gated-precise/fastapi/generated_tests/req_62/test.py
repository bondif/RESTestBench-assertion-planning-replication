import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_user_with_null_password():
    """
    Attempt to register a new user with a null password and verify that the
    API returns a 422 validation error.
    """
    payload = {
        "email": "test62@example.com",
        "password": None,          # intentionally null to trigger validation
        "full_name": "Test User",
    }

    response = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)

    # The response status should be 422 indicating a validation error.
    assert response.status_code == 422
