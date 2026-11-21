import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_can_delete_registered_user():
    # Step 1: Authenticate as superuser
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    
    # Assertion 1: Superuser can authenticate successfully
    assert login_response.status_code == 200, f"Expected 200 for superuser login, got {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create a registered user to delete
    # Generate a unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    new_user_email = f"test_user_{unique_id}@example.com"
    new_user_password = "password123"
    
    create_user_payload = {
        "email": new_user_email,
        "password": new_user_password,
        "full_name": "Test User"
    }
    
    create_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=headers,
        json=create_user_payload
    )
    
    # Structural precondition: User creation should succeed
    assert create_response.status_code == 200, f"Expected 200 for user creation, got {create_response.status_code}: {create_response.text}"
    
    user_data = create_response.json()
    assert "id" in user_data, "User ID not found in creation response"
    user_id = user_data["id"]
    
    # Step 3: Delete the registered user as superuser
    delete_response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    
    # Assertion 2: Superuser can delete a registered user
    assert delete_response.status_code == 200, f"Expected 200 for user deletion, got {delete_response.status_code}: {delete_response.text}"
    
    # Verify the response contains a message as per schema
    delete_data = delete_response.json()
    assert "message" in delete_data, "Message not found in deletion response"
