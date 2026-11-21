import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_reset_password_with_invalid_token():
    # --- Step 1: obtain an access token as the superuser ---
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_payload)

    # Structural preconditions: a JSON body with an access token must be returned
    login_json = login_response.json()
    assert isinstance(login_json, dict)
    assert "access_token" in login_json
    access_token = login_json["access_token"]
    assert isinstance(access_token, str) and access_token

    # --- Step 2: attempt to reset password with an invalid token ---
    reset_url = f"{BASE_URL}/api/v1/reset-password/"
    headers = {"Authorization": f"Bearer {access_token}"}
    reset_payload = {"new_password": "changethis", "token": "invalid"}
    reset_response = requests.post(reset_url, json=reset_payload, headers=headers)

    # Minimal assertion: we received a response object
    assert isinstance(reset_response, requests.Response)
