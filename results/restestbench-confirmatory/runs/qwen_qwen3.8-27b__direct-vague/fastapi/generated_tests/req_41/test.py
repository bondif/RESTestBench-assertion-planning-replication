import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_can_delete_registered_user():
    """
    Verify that a superuser (admin@example.com) can delete a registered user.
    
    Steps:
    1. Login as superuser to get access token
    2. Create a new registered user (non-superuser)
    3. Delete the created user using the superuser's token
    4. Verify the deletion was successful
    5. Verify the user is no longer accessible
    """
    # Step 1: Login as superuser
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    assert token_data.get("token_type", "bearer") == "bearer"
    
    # Step 2: Create a new registered user (non-superuser)
    # Generate a unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    new_user_email = f"test_user_{unique_id}@example.com"
    new_user_password = "password123"
    new_user_full_name = "Test User"
    
    create_user_data = {
        "email": new_user_email,
        "password": new_user_password,
        "full_name": new_user_full_name,
        "is_active": True,
        "is_superuser": False
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=create_user_data,
        headers=headers
    )
    
    assert create_response.status_code == 200, f"User creation failed with status {create_response.status_code}: {create_response.text}"
    
    created_user = create_response.json()
    assert "id" in created_user, "User ID not found in creation response"
    assert "email" in created_user, "User email not found in creation response"
    assert created_user["email"] == new_user_email, f"Email mismatch: expected {new_user_email}, got {created_user['email']}"
    assert created_user.get("is_superuser", False) == False, "Created user should not be a superuser"
    
    user_id = created_user["id"]
    
    # Step 3: Delete the created user using the superuser's token
    delete_response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    
    assert delete_response.status_code == 200, f"User deletion failed with status {delete_response.status_code}: {delete_response.text}"
    
    delete_data = delete_response.json()
    assert "message" in delete_data, "Message not found in deletion response"
    assert isinstance(delete_data["message"], str), "Message should be a string"
    
    # Step 4: Verify the user is no longer accessible
    # Try to get the deleted user - should return 404 or similar error
    get_deleted_user_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers
    )
    
    # The user should no longer exist, so we expect a 404 or 400 error
    assert get_deleted_user_response.status_code in [404, 400, 403], \
        f"Expected user to be deleted, but got status {get_deleted_user_response.status_code}: {get_deleted_user_response.text}"
    
    # If 404, the user is truly gone
    if get_deleted_user_response.status_code == 404:
        assert "detail" in get_deleted_user_response.json() or "message" in get_deleted_user_response.json()
