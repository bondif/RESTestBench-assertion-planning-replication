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


def create_test_user(token, email, password, full_name):
    """Create a test user using admin token."""
    response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        },
        json={
            "email": email,
            "password": password,
            "full_name": full_name
        }
    )
    return response


def test_admin_cannot_change_user_email_to_existing_email():
    """
    Verify an admin cannot change a user's email to an email already used by another user.
    """
    # Step 1: Get admin token
    admin_token = get_admin_token()
    
    # Step 2: Create two test users with unique emails
    unique_suffix = str(uuid.uuid4())[:8]
    user1_email = f"user1_{unique_suffix}@test.com"
    user2_email = f"user2_{unique_suffix}@test.com"
    test_password = "password123"
    
    # Create first user
    response1 = create_test_user(admin_token, user1_email, test_password, "Test User 1")
    assert response1.status_code == 200, f"Failed to create first user: {response1.text}"
    user1_data = response1.json()
    user1_id = user1_data["id"]
    assert user1_data["email"] == user1_email
    
    # Create second user
    response2 = create_test_user(admin_token, user2_email, test_password, "Test User 2")
    assert response2.status_code == 200, f"Failed to create second user: {response2.text}"
    user2_data = response2.json()
    user2_id = user2_data["id"]
    assert user2_data["email"] == user2_email
    
    # Step 3: Attempt to change user1's email to user2's email (which already exists)
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/{user1_id}",
        headers={
            "Authorization": f"Bearer {admin_token}",
            "Content-Type": "application/json"
        },
        json={
            "email": user2_email
        }
    )
    
    # The API should reject this change because the email is already in use
    # Expected: 400 Bad Request or 409 Conflict or similar error
    assert update_response.status_code in [400, 409, 422], \
        f"Expected error status code (400, 409, or 422) when trying to set duplicate email, " \
        f"but got {update_response.status_code}: {update_response.text}"
    
    # Verify the error response contains meaningful information
    if update_response.status_code in [400, 409, 422]:
        try:
            error_data = update_response.json()
            # Check that there's some error detail
            assert "detail" in error_data or "message" in error_data or "error" in error_data, \
                f"Error response should contain detail/message/error field: {error_data}"
        except ValueError:
            # If response is not JSON, just verify it's not a success
            pass
    
    # Step 4: Verify that user1's email has NOT been changed
    verify_response = requests.get(
        f"{BASE_URL}/api/v1/users/{user1_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert verify_response.status_code == 200, f"Failed to verify user1: {verify_response.text}"
    user1_after = verify_response.json()
    assert user1_after["email"] == user1_email, \
        f"User1's email should not have been changed. Expected {user1_email}, got {user1_after['email']}"
    
    # Step 5: Verify that user2's email is still intact
    verify_response2 = requests.get(
        f"{BASE_URL}/api/v1/users/{user2_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert verify_response2.status_code == 200, f"Failed to verify user2: {verify_response2.text}"
    user2_after = verify_response2.json()
    assert user2_after["email"] == user2_email, \
        f"User2's email should not have been changed. Expected {user2_email}, got {user2_after['email']}"
    
    # Cleanup: Delete both test users
    delete_response1 = requests.delete(
        f"{BASE_URL}/api/v1/users/{user1_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    # Don't assert on cleanup, but log if it fails
    
    delete_response2 = requests.delete(
        f"{BASE_URL}/api/v1/users/{user2_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
