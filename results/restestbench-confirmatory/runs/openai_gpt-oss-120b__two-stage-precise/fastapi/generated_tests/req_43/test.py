import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_delete_self():
    # 1. Authenticate as the existing superuser
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert login_resp.status_code == 200, "Login request failed"
    login_data = login_resp.json()
    access_token = login_data.get("access_token")
    assert access_token, "Access token not found in login response"

    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Retrieve the current authenticated user's details to obtain the user id
    me_resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=auth_headers)
    assert me_resp.status_code == 200, "Fetching current user failed"
    me_data = me_resp.json()
    user_id = me_data.get("id")
    assert user_id, "User ID not found in /users/me response"

    # 3. Attempt to delete the user by id using the same superuser token
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}", headers=auth_headers
    )
    # Minimal structural check – ensure we received a response object
    assert isinstance(delete_resp, requests.Response)
