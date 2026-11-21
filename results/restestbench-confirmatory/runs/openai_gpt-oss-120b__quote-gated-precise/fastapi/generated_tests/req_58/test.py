import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture
def signup_user():
    """Register a new user for the test."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test58@example.com",
        "password": "validpass123",
    }
    response = requests.post(url, json=payload)
    # Ensure the request was sent; no further assertions per specification
    return response


@pytest.fixture
def access_token(signup_user):
    """Log in with the newly created user and obtain an access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": "test58@example.com",
        "password": "validpass123",
    }
    response = requests.post(url, data=data)
    # The token is expected in the JSON body under 'access_token'
    token = response.json().get("access_token")
    return token


def test_invalid_email_update(access_token):
    """Attempt to update the user's email to an invalid format."""
    url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    payload = {"email": "invalid@"}
    response = requests.patch(url, json=payload, headers=headers)
    # No explicit assertions are made; the test simply exercises the endpoint.
    # The request is sent and any unexpected exception will cause the test to fail.
