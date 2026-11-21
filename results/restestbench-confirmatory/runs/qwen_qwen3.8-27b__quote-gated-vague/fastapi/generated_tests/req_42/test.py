import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_delete_non_existing_user_rejected():
    # Step 1: Login as admin to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    # Step 2: Attempt to delete a non-existing user
    # Generate a random UUID that is highly unlikely to exist
    non_existing_user_id = str(uuid.uuid4())
    delete_url = f"{BASE_URL}/api/v1/users/{non_existing_user_id}"
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Assert that the deletion was rejected
    # Typically, deleting a non-existing resource results in a 404 Not Found
    # The requirement states "gets rejected", which implies a non-success status code
    # 404 is the standard HTTP status for "Not Found"
    assert delete_response.status_code == 404, f"Expected 404 for non-existing user, but got {delete_response.status_code}"
