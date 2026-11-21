import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_invalid_email_update():
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test58@example.com",
        "password": "validpass123",
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    assert signup_resp.status_code == 200, "User registration should succeed with HTTP 200"

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "test58@example.com",
        "password": "validpass123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, "Login should succeed with HTTP 200"
    token = login_resp.json().get("access_token")
    assert token, "Login response must contain an access token"

    # 3. Attempt to update the profile with an invalid email
    update_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {token}"}
    update_payload = {"email": "invalid@"}
    update_resp = requests.patch(update_url, json=update_payload, headers=headers)
    assert update_resp.status_code == 422, "Updating with an invalid email should return HTTP 422"
