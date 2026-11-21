import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_admin_token():
    """Obtain an access token for the admin user."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload)
    response.raise_for_status()
    return response.json()["access_token"]


def test_get_user_by_invalid_uuid():
    """
    Getting user by ID should reject invalid UUID format.
    Test with 'not-a-uuid' string.
    """
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Use an obviously invalid UUID string
    invalid_user_id = "not-a-uuid"
    url = f"{BASE_URL}/api/v1/users/{invalid_user_id}"

    response = requests.get(url, headers=headers)

    # The API should reject the request due to invalid UUID format.
    assert response.status_code == 422
