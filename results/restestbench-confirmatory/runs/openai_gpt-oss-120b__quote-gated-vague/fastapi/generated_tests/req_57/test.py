import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_user_registration_rejects_invalid_email():
    """
    User registration should reject an invalid email format.
    The test uses the string 'not-an-email' as the email value.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "not-an-email",          # invalid email format
        "password": "Password123!",       # meets password requirements
        # "full_name" is optional; omitted
    }

    response = requests.post(url, json=payload)

    # The API is expected to return a 422 Validation Error for an invalid email.
    assert response.status_code == 422
