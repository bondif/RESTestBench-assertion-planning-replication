import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_invalid_user_uuid_returns_422():
    # 1. Log in as superuser to obtain an access token
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
    )
    # Structural precondition: login must succeed and return a token
    assert login_response.status_code == 200, "Login request failed"
    token = login_response.json().get("access_token")
    assert token, "Access token not found in login response"

    # 2. Attempt to GET a user with an invalid UUID format
    headers = {"Authorization": f"Bearer {token}"}
    invalid_uuid = "not-a-uuid"
    user_response = requests.get(
        f"{BASE_URL}/api/v1/users/{invalid_uuid}",
        headers=headers,
    )

    # 3. Verify that the response status code is 422 (validation error)
    assert user_response.status_code == 422, (
        f"Expected status code 422 for invalid UUID, got {user_response.status_code}"
    )
