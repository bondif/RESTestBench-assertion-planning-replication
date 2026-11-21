import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_delete_own_account_by_id():
    # Login as superuser
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
            "grant_type": "password",
        },
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Get current user (superuser) to obtain their own id
    me_response = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert me_response.status_code == 200, f"Failed to get current user: {me_response.text}"
    me_data = me_response.json()
    user_id = me_data["id"]

    # Attempt to delete own account by id
    delete_response = requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)
    # A superuser cannot delete their own account by their own id.
    # The API should reject this operation, typically with a 400 or 403 status code.
    assert delete_response.status_code in [400, 403, 409], (
        f"Expected deletion to be rejected, but got status {delete_response.status_code}: {delete_response.text}"
    )
