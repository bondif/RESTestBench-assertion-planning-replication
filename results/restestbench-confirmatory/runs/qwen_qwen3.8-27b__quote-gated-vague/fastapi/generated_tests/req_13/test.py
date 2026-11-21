import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_login_rejects_wrong_password():
    """
    Check that log in rejects a wrong password.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "wrongpassword123",
        "scope": "",
        "client_id": "",
        "client_secret": "",
    }
    response = requests.post(url, data=data)
    # The login endpoint should reject the request with an incorrect password.
    # Typically this results in a 401 Unauthorized or 400 Bad Request.
    assert response.status_code in [400, 401], f"Expected 400 or 401, got {response.status_code}"
