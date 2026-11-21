import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_login_returns_valid_access_token():
    # Step 1: Perform login
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    response = requests.post(login_url, data=data)

    # Assertion 1: HTTP status 200
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Parse response body
    body = response.json()

    # Assertion 2: Non-empty 'access_token' field
    assert "access_token" in body, "Response body does not contain 'access_token'"
    access_token = body["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "'access_token' is empty or not a string"

    # Assertion 3: The access_token is a valid bearer token for subsequent requests
    # Use the token to call an authenticated endpoint, e.g., /api/v1/users/me
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)

    # A valid token should result in a 200 response for an authenticated endpoint
    assert me_response.status_code == 200, f"Expected status 200 when using access token, got {me_response.status_code}"
