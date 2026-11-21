import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_duplicate_admin_user_creation_is_rejected():
    # ------------------------------------------------------------------
    # 1. Obtain an access token for the admin user.
    # ------------------------------------------------------------------
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, "Login should succeed for the admin user"

    token_data = login_resp.json()
    # Structural precondition: the token response must contain an access token.
    assert "access_token" in token_data, "Token response missing 'access_token' field"
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ------------------------------------------------------------------
    # 2. Attempt to create a new user with the same email as the admin.
    # ------------------------------------------------------------------
    create_user_url = f"{BASE_URL}/api/v1/users/"
    user_payload = {
        "email": "admin@example.com",          # duplicate email
        "password": "AnotherPass123!",         # meets password constraints
        "full_name": "Admin Duplicate",
        "is_active": True,
        "is_superuser": False,
    }
    create_resp = requests.post(create_user_url, json=user_payload, headers=auth_headers)

    # ------------------------------------------------------------------
    # 3. Verify that the duplicate creation is rejected.
    # ------------------------------------------------------------------
    # The requirement states that duplicate creation "must be rejected".
    # We assert that the response is not a successful 200 OK.
    assert create_resp.status_code != 200, (
        f"Duplicate admin user creation should be rejected, got status {create_resp.status_code}"
    )
