import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_password_update_validation_error():
    # 1. Register a new user
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": "test50@example.com",
            "password": "oldpass123"
        },
    )
    assert signup_resp.status_code == 200, "User registration should succeed (200)"

    # 2. Log in to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "test50@example.com",
            "password": "oldpass123"
        },
    )
    assert login_resp.status_code == 200, "Login should succeed (200)"
    token_data = login_resp.json()
    assert "access_token" in token_data, "Login response must contain an access token"
    access_token = token_data["access_token"]

    # 3. Attempt to update the password with an invalid new password (7 characters)
    password_update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json={
            "current_password": "oldpass123",
            "new_password": "1234567"  # exactly 7 characters, below the 8‑char minimum
        },
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert (
        password_update_resp.status_code == 422
    ), "Updating password with too short new password should return 422 validation error"
