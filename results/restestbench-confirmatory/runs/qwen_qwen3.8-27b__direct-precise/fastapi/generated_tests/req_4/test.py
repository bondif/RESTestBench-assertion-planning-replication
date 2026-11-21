import pytest
import requests
import uuid
import time


def test_user_permission_denied_on_item_read():
    """
    Test that a second user cannot read an item created by the first user.
    Expected: 400 status code with detail "Not enough permissions"
    """
    base_url = "http://localhost:8000"
    
    # Generate unique email addresses to avoid conflicts
    timestamp = int(time.time())
    user1_email = f"test_user1_{timestamp}_{uuid.uuid4().hex[:8]}@test.com"
    user2_email = f"test_user2_{timestamp}_{uuid.uuid4().hex[:8]}@test.com"
    password = "TestPass123!"
    
    # Step 1: Register first user
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": user1_email,
        "password": password,
        "full_name": "Test User One"
    }
    
    response = requests.post(register_url, json=register_payload)
    assert response.status_code == 200, f"Failed to register user 1: {response.text}"
    user1_data = response.json()
    assert "id" in user1_data, "User 1 registration response missing 'id'"
    assert user1_data["email"] == user1_email, "User 1 email mismatch"
    
    # Step 2: Get access token for first user
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": user1_email,
        "password": password
    }
    
    response = requests.post(login_url, data=login_data)
    assert response.status_code == 200, f"Failed to login user 1: {response.text}"
    token1_data = response.json()
    assert "access_token" in token1_data, "Login response missing 'access_token'"
    access_token1 = token1_data["access_token"]
    
    # Step 3: Create an item with the first user's token
    create_item_url = f"{base_url}/api/v1/items/"
    item_payload = {
        "title": "Test Item",
        "description": "An item created by user 1"
    }
    headers1 = {
        "Authorization": f"Bearer {access_token1}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(create_item_url, json=item_payload, headers=headers1)
    assert response.status_code == 200, f"Failed to create item: {response.text}"
    item_data = response.json()
    assert "id" in item_data, "Item creation response missing 'id'"
    item_id = item_data["id"]
    assert item_data["owner_id"] == user1_data["id"], "Item owner_id does not match user 1"
    
    # Step 4: Register second user
    register_payload2 = {
        "email": user2_email,
        "password": password,
        "full_name": "Test User Two"
    }
    
    response = requests.post(register_url, json=register_payload2)
    assert response.status_code == 200, f"Failed to register user 2: {response.text}"
    user2_data = response.json()
    assert "id" in user2_data, "User 2 registration response missing 'id'"
    assert user2_data["email"] == user2_email, "User 2 email mismatch"
    
    # Step 5: Get access token for second user
    login_data2 = {
        "username": user2_email,
        "password": password
    }
    
    response = requests.post(login_url, data=login_data2)
    assert response.status_code == 200, f"Failed to login user 2: {response.text}"
    token2_data = response.json()
    assert "access_token" in token2_data, "Login response missing 'access_token'"
    access_token2 = token2_data["access_token"]
    
    # Step 6: Attempt to read the item using the second user's token
    read_item_url = f"{base_url}/api/v1/items/{item_id}"
    headers2 = {
        "Authorization": f"Bearer {access_token2}"
    }
    
    response = requests.get(read_item_url, headers=headers2)
    
    # Verify the response status code is 400
    assert response.status_code == 400, f"Expected status code 400, got {response.status_code}. Response: {response.text}"
    
    # Verify the response body contains a detail field with the value "Not enough permissions"
    response_body = response.json()
    assert "detail" in response_body, f"Response body missing 'detail' field. Body: {response_body}"
    assert response_body["detail"] == "Not enough permissions", f"Expected detail 'Not enough permissions', got '{response_body['detail']}'"
