import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_admin_password_change_rejected():
    # 1. Obtain an access token for the admin user
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert token_resp.status_code == 200, "Login should succeed for admin credentials"
    token_json = token_resp.json()
    assert "access_token" in token_json, "Response must contain an access token"
    access_token = token_json["access_token"]

    # 2. Attempt to change the admin's own password using the same incorrect string
    headers = {"Authorization": f"Bearer {access_token}"}
    payload = {
        "current_password": "wrongpass123",
        "new_password": "wrongpass123",
    }
    change_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password", json=payload, headers=headers
    )

    # 3. Verify that the request is rejected (i.e., not a successful 200 response)
    assert change_resp.status_code != 200, "Password change with identical incorrect values should be rejected"
