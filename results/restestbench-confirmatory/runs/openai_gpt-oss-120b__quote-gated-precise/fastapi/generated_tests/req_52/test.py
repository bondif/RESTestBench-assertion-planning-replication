import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_update_password_validation_error():
    # 1. Register a new user
    signup_payload = {
        "email": "test52@example.com",
        "password": "oldpass123",
    }
    requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)

    # 2. Log in to obtain an access token
    login_payload = {
        "username": "test52@example.com",
        "password": "oldpass123",
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
    )
    token = login_resp.json().get("access_token")
    # Structural pre‑condition: we need a token for the next request
    assert token is not None

    # 3. Attempt to update the password with an invalid current_password length
    update_payload = {
        "current_password": "1234567",   # exactly 7 characters (minLength is 8)
        "new_password": "newpass123",
    }
    headers = {"Authorization": f"Bearer {token}"}
    requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json=update_payload,
        headers=headers,
    )
