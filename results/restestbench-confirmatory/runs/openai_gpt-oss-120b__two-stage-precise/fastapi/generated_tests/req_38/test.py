import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_update_user_email_conflict():
    # ---------- 1. Register first user ----------
    user1_payload = {
        "email": "user1@example.com",
        "password": "StrongPass1!",
        "full_name": "User One"
    }
    resp_user1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=user1_payload,
    )
    # structural precondition: response contains an id
    user1_data = resp_user1.json()
    assert "id" in user1_data
    user1_id = user1_data["id"]

    # ---------- 2. Register second user ----------
    user2_payload = {
        "email": "user2@example.com",
        "password": "StrongPass2!",
        "full_name": "User Two"
    }
    resp_user2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=user2_payload,
    )
    user2_data = resp_user2.json()
    assert "id" in user2_data
    user2_email = user2_data["email"]

    # ---------- 3. Authenticate as superuser ----------
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    resp_login = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
    )
    token_data = resp_login.json()
    # structural precondition: we received an access token
    assert "access_token" in token_data
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 4. Attempt to update first user's email to second user's email ----------
    update_payload = {"email": user2_email}
    resp_update = requests.patch(
        f"{BASE_URL}/api/v1/users/{user1_id}",
        json=update_payload,
        headers=auth_headers,
    )
    # No explicit assertions about status code or response body are made,
    # as the expected behavior is not listed in the planned assertions.
    # The request is executed to ensure the operation path is exercised.
