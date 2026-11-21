import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def get_access_token(username: str, password: str) -> str:
    """Get an access token for the given credentials."""
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": username,
            "password": password,
            "grant_type": "password",
        },
    )
    assert response.status_code == 200, f"Failed to get access token: {response.text}"
    return response.json()["access_token"]


def create_user(email: str, password: str, full_name: str = None, is_superuser: bool = False) -> dict:
    """Create a new user using the private endpoint (no auth required)."""
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name or f"User {uuid.uuid4().hex[:8]}",
        "is_verified": True,
    }
    response = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=payload,
    )
    assert response.status_code == 200, f"Failed to create user: {response.text}"
    return response.json()


def test_user_cannot_delete_another_user():
    """
    Test that a regular user cannot delete another user.
    
    Scenario:
    1. Create two users (user1 and user2)
    2. Log in as user1
    3. Attempt to delete user2 using user1's token
    4. Assert that the deletion fails (should return 403 Forbidden or similar error)
    """
    # Generate unique emails for test users
    unique_suffix = uuid.uuid4().hex[:8]
    user1_email = f"user1_{unique_suffix}@test.com"
    user2_email = f"user2_{unique_suffix}@test.com"
    password = "TestPass123!"
    
    # Create user1
    user1 = create_user(user1_email, password, full_name="Test User 1")
    user1_id = user1["id"]
    
    # Create user2
    user2 = create_user(user2_email, password, full_name="Test User 2")
    user2_id = user2["id"]
    
    # Verify users are different
    assert user1_id != user2_id, "User IDs should be different"
    
    # Log in as user1
    token1 = get_access_token(user1_email, password)
    
    # Attempt to delete user2 using user1's token
    headers = {
        "Authorization": f"Bearer {token1}",
    }
    
    response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user2_id}",
        headers=headers,
    )
    
    # The deletion should fail - user1 should not be able to delete user2
    # Expected: 403 Forbidden (or 404 if the API hides the existence of other users)
    # But most importantly, it should NOT be 200 (successful deletion)
    assert response.status_code != 200, (
        f"User1 should not be able to delete user2. "
        f"Expected non-200 status, but got {response.status_code}. "
        f"Response: {response.text}"
    )
    
    # Verify that user2 still exists by trying to read it
    # We can use user1's token to try to read user2, or we can just verify
    # that the delete didn't succeed by checking the status code was not 200
    
    # Additionally, verify that user2 is still active by logging in as user2
    token2 = get_access_token(user2_email, password)
    assert token2 is not None, "User2 should still be able to log in after failed deletion attempt"
    
    # Verify user2 still exists by reading their own profile
    response_me = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {token2}"},
    )
    assert response_me.status_code == 200, f"User2 should still exist: {response_me.text}"
    user2_me = response_me.json()
    assert user2_me["id"] == user2_id, "User2's ID should match"
    assert user2_me["email"] == user2_email, "User2's email should match"
