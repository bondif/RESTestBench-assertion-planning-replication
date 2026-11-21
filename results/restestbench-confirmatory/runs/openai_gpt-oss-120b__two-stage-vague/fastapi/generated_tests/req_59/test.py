import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_admin_token():
    """Obtain an OAuth2 access token using the admin credentials."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(login_url, data=payload)
    assert resp.status_code == 200, "Login failed, cannot obtain access token"
    return resp.json()["access_token"]


def test_get_user_invalid_uuid():
    """
    Verify that requesting a user with an invalid UUID string returns HTTP 422.
    """
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Use an obviously invalid UUID string
    invalid_user_id = "not-a-uuid"
    url = f"{BASE_URL}/api/v1/users/{invalid_user_id}"

    response = requests.get(url, headers=headers)

    # The endpoint should reject the malformed UUID with a validation error (422)
    assert response.status_code == 422
