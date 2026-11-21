import pytest
import requests
import uuid
import time


def test_update_item_with_wrong_user_token():
    base_url = "http://localhost:8000"
    
    # Generate unique email addresses to avoid conflicts
    timestamp = int(time.time())
    user1_email = f"test_user1_{timestamp}_{uuid.uuid4().hex[:8]}@test.com"
    user2_email = f"test_user2_{timestamp}_{uuid.uuid4().hex[:8]}@test.com"
    password = "testpass123"
    
    # Step 1: Register first normal user
    register_url = f"{base_url}/api/v1/users/signup"
    register_data = {
        "email": user1_email,
        "password": password,
        "full_name": "Test User 1"
    }
    response = requests.post(register_url, json=register_data)
    assert response.status_code == 200, f"Failed to register first user: {response.text}"
    user1_data = response.json()
    assert "id" in user1_data
    assert user1_data["email"] == user1_email
    
    # Step 2: Login as first user to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": user1_email,
        "password": password
    }
    response = requests.post(login_url, data=login_data)
    assert response.status_code == 200, f"Failed to login as first user: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data
    user1_token = token_data["access_token"]
    
    # Step 3: Create an item using first user's token
    create_item_url = f"{base_url}/api/v1/items/"
    item_data = {
        "title": "Test Item",
        "description": "A test item created by user 1"
    }
    headers = {
        "Authorization": f"Bearer {user1_token}",
        "Content-Type": "application/json"
    }
    response = requests.post(create_item_url, json=item_data, headers=headers)
    assert response.status_code == 200, f"Failed to create item: {response.text}"
    item_data_response = response.json()
    assert "id" in item_data_response
    assert item_data_response["title"] == "Test Item"
    item_id = item_data_response["id"]
    
    # Step 4: Register second normal user
    register_data2 = {
        "email": user2_email,
        "password": password,
        "full_name": "Test User 2"
    }
    response = requests.post(register_url, json=register_data2)
    assert response.status_code == 200, f"Failed to register second user: {response.text}"
    user2_data = response.json()
    assert "id" in user2_data
    assert user2_data["email"] == user2_email
    
    # Step 5: Login as second user to get access token
    login_data2 = {
        "username": user2_email,
        "password": password
    }
    response = requests.post(login_url, data=login_data2)
    assert response.status_code == 200, f"Failed to login as second user: {response.text}"
    token_data2 = response.json()
    assert "access_token" in token_data2
    user2_token = token_data2["access_token"]
    
    # Step 6: Attempt to update the first user's item using second user's token
    update_item_url = f"{base_url}/api/v1/items/{item_id}"
    update_data = {
        "title": "Updated Item Title",
        "description": "Updated description"
    }
    headers2 = {
        "Authorization": f"Bearer {user2_token}",
        "Content-Type": "application/json"
    }
    response = requests.put(update_item_url, json=update_data, headers=headers2)
    
    # Verify that the update operation fails with HTTP status code 400
    assert response.status_code == 400, f"Expected status code 400, but got {response.status_code}: {response.text}"
    
    # Verify the detail field contains 'Not enough permissions'
    response_json = response.json()
    assert "detail" in response_json, f"Response does not contain 'detail' field: {response_json}"
    assert response_json["detail"] == "Not enough permissions", f"Expected detail to be 'Not enough permissions', but got: {response_json['detail']}"
