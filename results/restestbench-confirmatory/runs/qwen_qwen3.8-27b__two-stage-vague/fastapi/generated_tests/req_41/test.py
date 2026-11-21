import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_superuser_can_delete_registered_user():
    # Step 1: Login as superuser to obtain access token
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200, "Superuser login failed"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create a registered user
    new_user_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    create_user_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=headers,
        json={
            "email": new_user_email,
            "password": "password123",
            "full_name": "Test User",
            "is_active": True,
            "is_superuser": False,
        },
    )
    assert create_user_response.status_code == 200, "Failed to create registered user"
    created_user = create_user_response.json()
    user_id = created_user["id"]

    # Step 3: Delete the registered user
    delete_response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
    )
    assert delete_response.status_code == 200, "Failed to delete registered user"

    # Step 4: Verify the user is no longer retrievable
    read_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
    )
    assert read_response.status_code == 404, "Deleted user should not be retrievable"
