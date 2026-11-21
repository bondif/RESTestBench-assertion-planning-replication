import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_retrieve_registered_user_by_id():
    # Step 1: Login with admin credentials to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Get the current user (admin) to obtain their ID
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Failed to get current user with status {me_response.status_code}: {me_response.text}"
    
    user_data = me_response.json()
    assert "id" in user_data, "User ID not found in response"
    user_id = user_data["id"]
    
    # Step 3: Retrieve the user by ID
    user_by_id_url = f"{BASE_URL}/api/v1/users/{user_id}"
    user_by_id_response = requests.get(user_by_id_url, headers=headers)
    assert user_by_id_response.status_code == 200, f"Failed to retrieve user by ID with status {user_by_id_response.status_code}: {user_by_id_response.text}"
    
    retrieved_user = user_by_id_response.json()
    assert "id" in retrieved_user, "Retrieved user does not contain ID"
    assert retrieved_user["id"] == user_id, "Retrieved user ID does not match the requested ID"
    assert "email" in retrieved_user, "Retrieved user does not contain email"
