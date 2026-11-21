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
            "grant_type": "password",
            "username": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        }
    )
    assert response.status_code == 200, f"Failed to get admin token: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data
    return token_data["access_token"]


def create_test_user(admin_token, email=None, password=None, full_name=None):
    """Create a test user using admin token."""
    if email is None:
        email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    if password is None:
        password = "testpass123"
    if full_name is None:
        full_name = "Test User"
    
    headers = {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }
    
    user_data = {
        "email": email,
        "password": password,
        "full_name": full_name,
        "is_active": True,
        "is_superuser": False
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=headers,
        json=user_data
    )
    assert response.status_code == 200, f"Failed to create test user: {response.text}"
    return response.json()


def test_password_recovery_flow_for_new_user():
    """
    Test the complete password recovery flow for a new user:
    1. Create a new user
    2. Request password recovery for that user
    3. Verify the recovery request was successful
    4. Verify the user can still log in with their original password
    """
    # Step 1: Get admin token
    admin_token = get_admin_token()
    
    # Step 2: Create a new test user
    test_email = f"recovery_test_{uuid.uuid4().hex[:8]}@example.com"
    test_password = "originalpass123"
    test_full_name = "Recovery Test User"
    
    user = create_test_user(admin_token, test_email, test_password, test_full_name)
    
    # Verify user was created correctly
    assert user["email"] == test_email
    assert user["id"] is not None
    assert user["is_active"] == True
    assert user["is_superuser"] == False
    
    user_id = user["id"]
    
    # Step 3: Request password recovery for the new user
    recovery_response = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{test_email}"
    )
    
    # The password recovery endpoint should return 200 with a message
    assert recovery_response.status_code == 200, f"Password recovery failed: {recovery_response.text}"
    
    recovery_data = recovery_response.json()
    assert "message" in recovery_data
    assert isinstance(recovery_data["message"], str)
    assert len(recovery_data["message"]) > 0
    
    # Step 4: Verify the user can still log in with their original password
    # (Password recovery should not change the password immediately)
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": test_email,
            "password": test_password
        }
    )
    
    assert login_response.status_code == 200, f"User should still be able to log in with original password: {login_response.text}"
    login_data = login_response.json()
    assert "access_token" in login_data
    assert login_data["token_type"] == "bearer"
    
    # Step 5: Verify the user's details are unchanged
    user_headers = {
        "Authorization": f"Bearer {login_data['access_token']}"
    }
    
    me_response = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers=user_headers
    )
    
    assert me_response.status_code == 200, f"Failed to get user me: {me_response.text}"
    me_data = me_response.json()
    
    assert me_data["email"] == test_email
    assert me_data["id"] == user_id
    assert me_data["is_active"] == True
    assert me_data["is_superuser"] == False
    
    # Step 6: Test that password recovery for a non-existent user also returns 200
    # (This is a security feature - don't reveal if email exists)
    non_existent_email = f"nonexistent_{uuid.uuid4().hex[:8]}@example.com"
    non_existent_recovery = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{non_existent_email}"
    )
    
    # Should still return 200 to not reveal if email exists
    assert non_existent_recovery.status_code == 200, f"Password recovery for non-existent user should return 200: {non_existent_recovery.text}"
    non_existent_data = non_existent_recovery.json()
    assert "message" in non_existent_data
    assert isinstance(non_existent_data["message"], str)
    
    # Step 7: Test password recovery with invalid email format
    invalid_email = "not-a-valid-email"
    invalid_recovery = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{invalid_email}"
    )
    
    # Should return 422 for invalid email format
    assert invalid_recovery.status_code == 422, f"Password recovery with invalid email should return 422: {invalid_recovery.text}"
    
    # Cleanup: Delete the test user
    delete_response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert delete_response.status_code == 200, f"Failed to delete test user: {delete_response.text}"
