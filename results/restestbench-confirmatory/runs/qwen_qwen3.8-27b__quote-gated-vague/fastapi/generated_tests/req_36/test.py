import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_superuser_can_change_registered_user_full_name():
    # Step 1: Login as superuser
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create a registered user (non-superuser)
    unique_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    user_create_data = {
        "email": unique_email,
        "password": "password123",
        "full_name": "Original Name"
    }
    create_user_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=user_create_data,
        headers=headers
    )
    assert create_user_response.status_code == 200, f"User creation failed: {create_user_response.text}"
    created_user = create_user_response.json()
    user_id = created_user["id"]

    # Step 3: Update the user's full_name as superuser
    new_full_name = "Updated Name"
    update_data = {
        "full_name": new_full_name
    }
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json=update_data,
        headers=headers
    )
    assert update_response.status_code == 200, f"User update failed: {update_response.text}"
    updated_user = update_response.json()
    
    # Assert that the full_name was changed
    assert updated_user["full_name"] == new_full_name, f"Full name was not updated correctly. Expected: {new_full_name}, Got: {updated_user['full_name']}"

    # Step 4: Cleanup - delete the created user
    delete_response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    # We don't strictly need to assert on cleanup, but it's good practice
    # The requirement only asks to check that the superuser can change the full_name
