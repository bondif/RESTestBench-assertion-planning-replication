import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def test_registered_user_can_delete_own_account():
    """
    Verify a registered user can delete their own account successfully.
    
    Steps:
    1. Register a new user
    2. Login as that user to get an access token
    3. Delete the user's own account using the token
    4. Verify the deletion was successful
    5. Verify the user can no longer access their profile
    """
    # Generate unique test data
    unique_id = str(uuid.uuid4())
    email = f"test_user_{unique_id}@example.com"
    password = "TestPass123!"
    full_name = f"Test User {unique_id[:8]}"
    
    # Step 1: Register a new user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    user_data = register_response.json()
    assert "id" in user_data, "User ID not found in registration response"
    assert "email" in user_data, "Email not found in registration response"
    assert user_data["email"] == email, f"Email mismatch: expected {email}, got {user_data['email']}"
    
    user_id = user_data["id"]
    
    # Step 2: Login as the registered user to get an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"
    
    # Set up authentication headers
    auth_headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    # Step 3: Verify the user can access their own profile before deletion
    me_url = f"{BASE_URL}/api/v1/users/me"
    me_response = requests.get(me_url, headers=auth_headers)
    assert me_response.status_code == 200, f"Failed to get user profile before deletion: {me_response.status_code}"
    
    me_data = me_response.json()
    assert me_data["id"] == user_id, f"User ID mismatch: expected {user_id}, got {me_data['id']}"
    assert me_data["email"] == email, f"Email mismatch: expected {email}, got {me_data['email']}"
    
    # Step 4: Delete the user's own account
    delete_response = requests.delete(me_url, headers=auth_headers)
    assert delete_response.status_code == 200, f"Account deletion failed with status {delete_response.status_code}: {delete_response.text}"
    
    delete_data = delete_response.json()
    assert "message" in delete_data, "Message not found in deletion response"
    assert isinstance(delete_data["message"], str), "Message should be a string"
    
    # Step 5: Verify the user can no longer access their profile
    # The token should be invalid or the user should no longer exist
    me_response_after = requests.get(me_url, headers=auth_headers)
    # After deletion, accessing /me should fail (401 or 404)
    assert me_response_after.status_code in [401, 404], f"Expected 401 or 404 after account deletion, got {me_response_after.status_code}"
    
    # Step 6: Verify login with the deleted account fails
    login_response_after = requests.post(login_url, data=login_data)
    assert login_response_after.status_code == 400, f"Expected 400 when logging in with deleted account, got {login_response_after.status_code}"
