import pytest
import requests


def test_get_user_with_invalid_uuid_returns_422():
    base_url = "http://localhost:8000"

    # Login as superuser to get token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"

    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Attempt to GET /api/v1/users/not-a-uuid (invalid UUID format)
    user_url = f"{base_url}/api/v1/users/not-a-uuid"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    response = requests.get(user_url, headers=headers)

    # Verify the response status is 422 (validation error)
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"
