import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def get_admin_token():
    """Get admin access token."""
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD,
            "grant_type": "password"
        }
    )
    assert response.status_code == 200, f"Failed to login as admin: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Access token not found in response"
    return token_data["access_token"]


def create_test_user(admin_token):
    """Create a test user with a known full_name."""
    test_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    test_password = "password123"
    original_full_name = "Original Test Name"
    
    response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers={
            "Authorization": f"Bearer {admin_token}",
            "Content-Type": "application/json"
        },
        json={
            "email": test_email,
            "password": test_password,
            "full_name": original_full_name,
            "is_active": True,
            "is_superuser": False
        }
    )
    assert response.status_code == 200, f"Failed to create test user: {response.text}"
    user_data = response.json()
    assert "id" in user_data, "User ID not found in response"
    assert user_data["email"] == test_email
    assert user_data["full_name"] == original_full_name
    return user_data


def test_superuser_can_change_registered_user_full_name():
    """
    Test that a superuser can change a registered user's full_name.
    """
    # Step 1: Get admin token
    admin_token = get_admin_token()
    
    # Step 2: Create a test user
    test_user = create_test_user(admin_token)
    user_id = test_user["id"]
    original_full_name = test_user["full_name"]
    
    # Step 3: Change the user's full_name using PATCH endpoint
    new_full_name = "Updated Test Name"
    response = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers={
            "Authorization": f"Bearer {admin_token}",
            "Content-Type": "application/json"
        },
        json={
            "full_name": new_full_name
        }
    )
    
    # Step 4: Verify the update was successful
    assert response.status_code == 200, f"Failed to update user full_name: {response.text}"
    updated_user = response.json()
    
    # Verify the response structure
    assert "id" in updated_user, "User ID not found in updated response"
    assert "email" in updated_user, "Email not found in updated response"
    assert "full_name" in updated_user, "Full name not found in updated response"
    
    # Verify the full_name was actually changed
    assert updated_user["id"] == user_id, "User ID mismatch after update"
    assert updated_user["full_name"] == new_full_name, f"Full name was not updated. Expected: {new_full_name}, Got: {updated_user['full_name']}"
    
    # Step 5: Verify by fetching the user again
    verify_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert verify_response.status_code == 200, f"Failed to fetch user after update: {verify_response.text}"
    verified_user = verify_response.json()
    assert verified_user["full_name"] == new_full_name, f"Full name not persisted. Expected: {new_full_name}, Got: {verified_user['full_name']}"
    
    # Step 6: Cleanup - delete the test user
    delete_response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert delete_response.status_code == 200, f"Failed to delete test user: {delete_response.text}"
