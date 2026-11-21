import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_admin_can_retrieve_registered_user_by_id():
    # 1. Obtain an access token using admin credentials
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert token_resp.status_code == 200, "Login should succeed for admin"
    token_data = token_resp.json()
    assert "access_token" in token_data, "Token response must contain an access_token"
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create a new user (the "registered user" we will later retrieve)
    create_user_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json={
            "email": "testuser@example.com",
            "password": "TestPass123!",
            "full_name": "Test User",
        },
        headers=auth_headers,
    )
    assert create_user_resp.status_code == 200, "User creation should succeed"
    created_user = create_user_resp.json()
    assert "id" in created_user, "Created user payload must contain an id"
    user_id = created_user["id"]

    # 3. Retrieve the user by ID using the admin token
    get_user_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
    )
    # Assertion aligned with the planned claim: retrieving a registered user by id should work
    assert get_user_resp.status_code == 200, "Fetching the user by ID should succeed"
    fetched_user = get_user_resp.json()
    # Verify that the fetched user is the one we created
    assert fetched_user.get("id") == user_id, "Fetched user ID must match the requested ID"
    assert fetched_user.get("email") == "testuser@example.com", "Fetched user email should match the created one"
