import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_self_delete():
    # 1. Authenticate as the superuser and obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert login_resp.status_code == 200, "Login failed"
    token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Retrieve the superuser's own user record to get the user id
    me_resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=auth_headers)
    assert me_resp.status_code == 200, "Fetching current user failed"
    user_id = me_resp.json()["id"]

    # 3. Attempt to delete the superuser's own account via the user‑by‑id endpoint
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}", headers=auth_headers
    )

    # 4. Verify that the operation does NOT succeed with a 200 status code
    assert delete_resp.status_code != 200, (
        f"Superuser was able to delete their own account (status {delete_resp.status_code})"
    )
