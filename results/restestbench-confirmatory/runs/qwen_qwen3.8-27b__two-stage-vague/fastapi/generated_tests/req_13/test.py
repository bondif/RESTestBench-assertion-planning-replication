import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_login_rejects_wrong_password():
    """
    Test that logging in with a valid username but an incorrect password is rejected.
    """
    # Use a known valid username (e.g., the default superuser) and an incorrect password
    username = "admin@example.com"
    wrong_password = "wrongpassword123"

    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": username,
        "password": wrong_password,
        "scope": "",
        "client_id": "",
        "client_secret": ""
    }

    response = requests.post(url, data=data)

    # Assertion 1: Must not return a 200 status code
    assert response.status_code != 200, f"Expected non-200 status code, but got {response.status_code}"

    # Assertion 2: Must not return a response body containing an 'access_token' field
    try:
        body = response.json()
        assert "access_token" not in body, "Response body should not contain 'access_token' field"
    except ValueError:
        # If the response is not valid JSON, it certainly doesn't contain an 'access_token' field
        pass
