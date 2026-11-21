import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_can_change_registered_user_full_name():
    # Step 1: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, "Superuser authentication failed"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create a registered user to update
    create_user_url = f"{BASE_URL}/api/v1/users/"
    new_user_data = {
        "email": "testuser@example.com",
        "password": "password123",
        "full_name": "Original Name"
    }
    create_response = requests.post(create_user_url, json=new_user_data, headers=headers)
    assert create_response.status_code == 200, "Failed to create test user"
    created_user = create_response.json()
    user_id = created_user["id"]

    # Step 3: Update the full_name of the registered user
    update_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    update_data = {
        "full_name": "Updated Name"
    }
    update_response = requests.patch(update_user_url, json=update_data, headers=headers)
    assert update_response.status_code == 200, "Failed to update user full_name"
    updated_user = update_response.json()
    assert updated_user["full_name"] == "Updated Name", "full_name was not updated correctly"
