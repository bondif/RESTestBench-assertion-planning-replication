import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_admin_password_change_is_rejected():
    # Step 1: Obtain an access token for the admin user
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    # Assertion: login should succeed with a 200 status and contain an access token
    assert login_response.status_code == 200
    token = login_response.json().get("access_token")
    assert token is not None

    # Step 2: Attempt to change the password using the same incorrect string for both fields
    headers = {"Authorization": f"Bearer {token}"}
    password_payload = {
        "current_password": "wrongpass123",
        "new_password": "wrongpass123",
    }
    change_response = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=password_payload,
        headers=headers,
    )
    # Assertion: the request should be rejected with a 422 Validation Error
    assert change_response.status_code == 422
