import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_user_as_admin_with_random_uuid_fails():
    # Login as admin
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, "Login failed"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Generate a random UUID
    random_user_id = str(uuid.uuid4())
    
    # Prepare update request
    update_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    update_payload = {
        "full_name": "Updated Name"
    }
    
    # Perform update
    update_response = requests.patch(update_url, headers=headers, json=update_payload)
    
    # The update should fail
    assert update_response.status_code != 200, "Update should have failed"
