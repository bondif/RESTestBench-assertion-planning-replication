import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_ENDPOINT = f"{BASE_URL}/api/v1/login/access-token"
ME_ENDPOINT = f"{BASE_URL}/api/v1/users/me"

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def test_admin_can_retrieve_own_profile():
    # 1. Log in as the superuser to obtain an access token
    login_response = requests.post(
        LOGIN_ENDPOINT,
        data={
            "username": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD,
        },
    )
    # Assertion: login returns 200 and contains an access_token
    assert login_response.status_code == 200, "Login did not succeed"
    login_json = login_response.json()
    assert "access_token" in login_json, "access_token missing in login response"

    token = login_json["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Retrieve the current user's profile
    me_response = requests.get(ME_ENDPOINT, headers=headers)
    # Assertion: profile retrieval returns 200
    assert me_response.status_code == 200, "Fetching profile failed"
    me_json = me_response.json()

    # Assertion: email matches the admin email
    assert me_json.get("email") == ADMIN_EMAIL, "Email does not match admin"

    # Assertion: is_active is true
    assert me_json.get("is_active") is True, "is_active is not true"

    # Assertion: is_superuser is true
    assert me_json.get("is_superuser") is True, "is_superuser is not true"
