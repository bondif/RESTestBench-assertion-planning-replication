import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_delete_own_account():
    # Step 1: Login as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, "Superuser should be able to obtain an access token"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Retrieve own user details
    me_url = f"{BASE_URL}/api/v1/users/me"
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, "Superuser should be able to retrieve their own user details"
    user_data = me_response.json()
    user_id = user_data["id"]

    # Step 3: Attempt to delete own account
    delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
    delete_response = requests.delete(delete_url, headers=headers)
    assert delete_response.status_code != 200, "Superuser should not be able to delete their own account"

    # Step 4: Verify account still exists
    me_response_after = requests.get(me_url, headers=headers)
    assert me_response_after.status_code == 200, "Superuser's account should still exist after failed deletion"
    user_data_after = me_response_after.json()
    assert user_data_after["id"] == user_id, "User ID should remain the same"
