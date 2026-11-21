import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_and_read_me():
    # ---------- Arrange ----------
    # Unique user data for the test run
    unique_id = uuid.uuid4().hex
    email = f"user_{unique_id}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"

    # ---------- Act ----------
    # 1. Register the user
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    # Ensure the response contains the expected email (basic sanity)
    assert signup_data.get("email") == email

    # 2. Obtain an access token via login
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert token_resp.status_code == 200, f"Token request failed: {token_resp.text}"
    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    assert access_token, "No access token returned"

    # 3. Call the protected endpoint to read the current user profile
    me_resp = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_resp.status_code == 200, f"Read me failed: {me_resp.text}"
    me_data = me_resp.json()

    # ---------- Assert ----------
    # Email matches the one used during registration
    assert me_data.get("email") == email, "Returned email does not match registration email"

    # is_active is true
    assert me_data.get("is_active") is True, "User is_active flag is not true"

    # is_superuser is false
    assert me_data.get("is_superuser") is False, "User is_superuser flag is not false"
