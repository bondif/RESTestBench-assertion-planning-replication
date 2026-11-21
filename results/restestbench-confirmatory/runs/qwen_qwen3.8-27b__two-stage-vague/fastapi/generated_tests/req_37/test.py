import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_user_as_admin_with_random_uuid_fails():
    # Step 1: Login as admin to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 1: A valid access token can be obtained
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Attempt to update a user with a random UUID
    random_user_id = str(uuid.uuid4())
    update_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    update_payload = {
        "full_name": "Updated Name"
    }
    
    update_response = requests.patch(update_url, headers=headers, json=update_payload)
    
    # Assertion 2: The update request fails (does not return a 2xx status code)
    assert not (200 <= update_response.status_code < 300), f"Update unexpectedly succeeded with status {update_response.status_code}"
