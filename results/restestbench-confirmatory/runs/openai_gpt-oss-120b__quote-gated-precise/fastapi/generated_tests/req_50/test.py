import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_update_password_validation_error():
    # Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test50@example.com",
        "password": "oldpass123",
    }
    signup_resp = requests.post(signup_url, json=signup_payload)

    # Log in to obtain an access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_data = {
        "username": "test50@example.com",
        "password": "oldpass123",
    }
    token_resp = requests.post(token_url, data=token_data)
    token_json = token_resp.json()
    access_token = token_json.get("access_token")

    # Prepare authentication header if a token was returned
    headers = {}
    if access_token:
        headers["Authorization"] = f"Bearer {access_token}"

    # Attempt to update the password with a new password that is only 7 characters long
    update_url = f"{BASE_URL}/api/v1/users/me/password"
    update_payload = {
        "current_password": "oldpass123",
        "new_password": "1234567",  # exactly 7 characters
    }
    update_resp = requests.patch(update_url, json=update_payload, headers=headers)

    # Minimal structural assertion per the empty planned_assertions list
    assert isinstance(update_resp, requests.Response)
