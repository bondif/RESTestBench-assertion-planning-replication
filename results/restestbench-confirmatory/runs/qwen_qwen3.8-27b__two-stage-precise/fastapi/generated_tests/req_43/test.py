import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_delete_themselves():
    # Step 1: Authenticate as superuser
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200
    token_data = login_response.json()
    access_token = token_data["access_token"]
    assert access_token  # non-empty

    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Retrieve current authenticated user's details
    me_response = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert me_response.status_code == 200
    me_data = me_response.json()
    user_id = me_data["id"]
    assert user_id  # non-empty

    # Step 3: Attempt to delete the user by id
    delete_response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
    )
    assert delete_response.status_code == 403
    delete_data = delete_response.json()
    assert delete_data["detail"] == "Super users are not allowed to delete themselves"
