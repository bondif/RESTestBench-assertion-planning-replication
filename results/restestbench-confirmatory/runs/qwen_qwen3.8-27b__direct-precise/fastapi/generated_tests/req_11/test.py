import pytest
import requests
import uuid
import time


def test_delete_item_insufficient_permissions():
    base_url = "http://localhost:8000"
    
    # Generate unique email addresses to avoid conflicts
    unique_id = str(uuid.uuid4())
    first_user_email = f"first_user_{unique_id}@test.com"
    second_user_email = f"second_user_{unique_id}@test.com"
    password = "testpass123"
    
    # Step 1: Register the first user
    register_url = f"{base_url}/api/v1/users/signup"
    register_payload = {
        "email": first_user_email,
        "password": password,
        "full_name": "First User"
    }
    response = requests.post(register_url, json=register_payload)
    assert response.status_code == 200, f"Failed to register first user: {response.text}"
    
    # Step 2: Obtain access token for the first user
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": first_user_email,
        "password": password
    }
    response = requests.post(login_url, data=login_data)
    assert response.status_code == 200, f"Failed to login first user: {response.text}"
    first_user_token = response.json()["access_token"]
    
    # Step 3: Create an item using the first user's token
    create_item_url = f"{base_url}/api/v1/items/"
    item_payload = {
        "title": "Test Item",
        "description": "A test item for permission testing"
    }
    headers = {
        "Authorization": f"Bearer {first_user_token}",
        "Content-Type": "application/json"
    }
    response = requests.post(create_item_url, json=item_payload, headers=headers)
    assert response.status_code == 200, f"Failed to create item: {response.text}"
    item_data = response.json()
    item_id = item_data["id"]
    
    # Step 4: Register the second normal user
    register_payload_second = {
        "email": second_user_email,
        "password": password,
        "full_name": "Second User"
    }
    response = requests.post(register_url, json=register_payload_second)
    assert response.status_code == 200, f"Failed to register second user: {response.text}"
    
    # Step 5: Obtain access token for the second user
    login_data_second = {
        "username": second_user_email,
        "password": password
    }
    response = requests.post(login_url, data=login_data_second)
    assert response.status_code == 200, f"Failed to login second user: {response.text}"
    second_user_token = response.json()["access_token"]
    
    # Step 6: Attempt to delete the item using the second user's token
    delete_item_url = f"{base_url}/api/v1/items/{item_id}"
    headers_second = {
        "Authorization": f"Bearer {second_user_token}"
    }
    response = requests.delete(delete_item_url, headers=headers_second)
    
    # Step 7: Verify the response
    assert response.status_code == 400, f"Expected status code 400, got {response.status_code}: {response.text}"
    response_body = response.json()
    assert "detail" in response_body, f"Response body does not contain 'detail' field: {response_body}"
    assert response_body["detail"] == "Not enough permissions", f"Expected detail 'Not enough permissions', got: {response_body['detail']}"
