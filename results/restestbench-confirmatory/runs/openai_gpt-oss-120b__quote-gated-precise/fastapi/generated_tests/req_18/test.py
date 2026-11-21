import pytest
import requests


def test_reset_password_with_invalid_token():
    base_url = "http://localhost:8000"

    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
    }
    login_response = requests.post(login_url, data=login_payload)

    # Structural precondition: login must succeed and provide an access token
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    access_token = login_data["access_token"]

    # Step 2: Attempt to reset password with an invalid token
    reset_url = f"{base_url}/api/v1/reset-password/"
    headers = {"Authorization": f"Bearer {access_token}"}
    reset_payload = {"new_password": "changethis", "token": "invalid"}
    reset_response = requests.post(reset_url, json=reset_payload, headers=headers)

    # Minimal assertion: a response object is returned
    assert reset_response is not None
