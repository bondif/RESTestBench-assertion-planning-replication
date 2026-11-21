import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def register_user(email, password, full_name):
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    response = requests.post(url, json=payload)
    return response


def login_user(email, password):
    """Login and get access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": email,
        "password": password
    }
    response = requests.post(url, data=data)
    return response


def test_cannot_change_email_to_already_registered():
    """
    Test that an authenticated user cannot change their email to an email
    already registered by another account.
    """
    # Generate unique emails for two users
    email1 = generate_unique_email()
    email2 = generate_unique_email()
    password = "TestPass123!"
    
    # Register first user
    resp1 = register_user(email1, password, "User One")
    assert resp1.status_code == 200, f"Failed to register user 1: {resp1.text}"
    user1_data = resp1.json()
    assert user1_data["email"] == email1
    
    # Register second user
    resp2 = register_user(email2, password, "User Two")
    assert resp2.status_code == 200, f"Failed to register user 2: {resp2.text}"
    user2_data = resp2.json()
    assert user2_data["email"] == email2
    
    # Login as user 1
    login_resp = login_user(email1, password)
    assert login_resp.status_code == 200, f"Failed to login user 1: {login_resp.text}"
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Try to change user 1's email to user 2's email (which is already registered)
    url = f"{BASE_URL}/api/v1/users/me"
    payload = {
        "email": email2
    }
    response = requests.patch(url, json=payload, headers=headers)
    
    # The API should reject this change because email2 is already taken
    # Expected: 400 Bad Request or 409 Conflict or similar error
    assert response.status_code in [400, 409, 422], (
        f"Expected error status code (400, 409, or 422) when trying to change email to an already registered one, "
        f"but got {response.status_code}: {response.text}"
    )
    
    # Verify that user 1's email has NOT been changed
    me_resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert me_resp.status_code == 200, f"Failed to get user 1 profile: {me_resp.text}"
    me_data = me_resp.json()
    assert me_data["email"] == email1, (
        f"User 1's email was incorrectly changed to {me_data['email']}, "
        f"expected it to remain {email1}"
    )
    
    # Cleanup: delete both users
    # Delete user 1
    del_resp1 = requests.delete(f"{BASE_URL}/api/v1/users/me", headers=headers)
    # We need a new token for user 2 to delete them
    login_resp2 = login_user(email2, password)
    if login_resp2.status_code == 200:
        token2 = login_resp2.json()["access_token"]
        headers2 = {"Authorization": f"Bearer {token2}"}
        del_resp2 = requests.delete(f"{BASE_URL}/api/v1/users/me", headers=headers2)
