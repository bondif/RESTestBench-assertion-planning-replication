import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_change_password_with_wrong_current_password():
    # Step 1: Sign in using the built-in admin account
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
        "client_id": None,
        "client_secret": None,
    }
    login_response = requests.post(login_url, data=login_payload)

    # Assert login response status is 200
    assert login_response.status_code == 200

    # Assert login response body contains a non-empty access_token
    login_data = login_response.json()
    access_token = login_data.get("access_token")
    assert access_token is not None
    assert isinstance(access_token, str)
    assert len(access_token) > 0

    # Step 2: Attempt to change the currently authenticated user's password
    # Generate a random string that does not match the real password
    random_password = f"random_{uuid.uuid4().hex}"

    password_update_url = f"{BASE_URL}/api/v1/users/me/password"
    password_update_payload = {
        "current_password": random_password,
        "new_password": random_password,
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    password_update_response = requests.patch(
        password_update_url, json=password_update_payload, headers=headers
    )

    # Assert password update response status is 400
    assert password_update_response.status_code == 400

    # Assert password update response body contains a detail field equal to 'Incorrect password'
    password_update_data = password_update_response.json()
    assert password_update_data.get("detail") == "Incorrect password"
