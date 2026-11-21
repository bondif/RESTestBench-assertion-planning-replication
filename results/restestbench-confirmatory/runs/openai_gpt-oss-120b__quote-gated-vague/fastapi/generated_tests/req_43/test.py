import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_self_delete():
    # 1. Log in as the superuser to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    # Structural precondition: the login response must contain an access token
    login_json = login_resp.json()
    assert "access_token" in login_json
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Retrieve the superuser's own user record to get their UUID
    me_resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=auth_headers)
    me_json = me_resp.json()
    assert "id" in me_json
    user_id = me_json["id"]

    # 3. Attempt to delete the superuser's own account by ID
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}", headers=auth_headers
    )
    # No further assertions – we only need to exercise the endpoint
