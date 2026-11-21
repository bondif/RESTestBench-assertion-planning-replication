import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_retrieve_registered_user_by_id():
    # Step 1: Obtain a valid access token using admin credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]

    # Step 2: Retrieve a registered user by ID using the admin access token
    # We need a valid user ID. Since we don't have a specific user ID from the requirement,
    # we'll assume the admin user exists and try to retrieve them.
    # However, we don't know the admin's ID directly. 
    # A common approach in such tests is to first list users or use a known ID.
    # But the requirement says "Retrieving a registered user by id should work."
    # Let's assume we can get the admin's ID from the /users/me endpoint or similar.
    # Actually, let's use the /users/me endpoint to get the current user's ID (admin's ID).
    
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Failed to get current user: {me_response.status_code} {me_response.text}"
    current_user = me_response.json()
    user_id = current_user["id"]
    
    # Now retrieve the user by ID
    user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    user_response = requests.get(user_url, headers=headers)
    assert user_response.status_code == 200, f"Failed to retrieve user by ID: {user_response.status_code} {user_response.text}"
    user_data = user_response.json()
    
    # Assert that the response is a UserPublic object (has required fields)
    assert "id" in user_data, "User ID not found in response"
    assert "email" in user_data, "User email not found in response"
    assert user_data["id"] == user_id, "Retrieved user ID does not match requested ID"
