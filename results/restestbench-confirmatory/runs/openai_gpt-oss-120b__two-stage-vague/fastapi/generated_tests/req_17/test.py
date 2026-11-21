import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_password_recovery_flow():
    # 1. Authenticate as superuser to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    # The token is needed for subsequent authenticated calls
    token = login_resp.json().get("access_token")
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a new user (the "new user" whose password will be recovered)
    new_user_email = f"user-{uuid.uuid4()}@example.com"
    create_user_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json={
            "email": new_user_email,
            "password": "StrongPass123!",
            "full_name": "Test User",
        },
        headers=auth_headers,
    )
    # 3. Initiate password recovery for the newly created user
    #    The endpoint expects the email as a path parameter.
    requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{new_user_email}",
        headers=auth_headers,
    )
