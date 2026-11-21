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


def test_registered_user_cannot_retrieve_another_user_by_id():
    """
    Test that a registered (non-superuser) user cannot retrieve another user by ID.
    
    Steps:
    1. Register two distinct users (user1 and user2)
    2. Login as user1 to get an access token
    3. Attempt to GET /api/v1/users/{user2_id} using user1's token
    4. Assert that the response is NOT 200 (should be 403 or 404)
    """
    # Generate unique emails and passwords
    email1 = generate_unique_email()
    email2 = generate_unique_email()
    password = "TestPass123!"
    full_name1 = "Test User One"
    full_name2 = "Test User Two"

    # Register user1
    resp1 = register_user(email1, password, full_name1)
    assert resp1.status_code == 200, f"Failed to register user1: {resp1.text}"
    user1_data = resp1.json()
    user1_id = user1_data["id"]
    assert user1_id, "User1 ID should be present"

    # Register user2
    resp2 = register_user(email2, password, full_name2)
    assert resp2.status_code == 200, f"Failed to register user2: {resp2.text}"
    user2_data = resp2.json()
    user2_id = user2_data["id"]
    assert user2_id, "User2 ID should be present"

    # Ensure the two users have different IDs
    assert user1_id != user2_id, "User1 and User2 should have different IDs"

    # Login as user1
    login_resp = login_user(email1, password)
    assert login_resp.status_code == 200, f"Failed to login as user1: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["access_token"]
    assert access_token, "Access token should be present"

    # Attempt to retrieve user2 by ID using user1's token
    url = f"{BASE_URL}/api/v1/users/{user2_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    response = requests.get(url, headers=headers)

    # A registered non-superuser user should NOT be able to retrieve another user by ID
    # Expected: 403 Forbidden or 404 Not Found
    assert response.status_code in [403, 404], (
        f"Expected status code 403 or 404 when a non-superuser tries to retrieve another user, "
        f"but got {response.status_code}. Response: {response.text}"
    )

    # If 403, verify it's a permission error
    if response.status_code == 403:
        # The response should indicate a permission/authorization issue
        assert response.status_code == 403

    # If 404, it means the user is not found (which also prevents retrieval)
    if response.status_code == 404:
        assert response.status_code == 404

    # Verify that the response does NOT contain user2's data
    if response.status_code == 200:
        # This should never happen, but if it does, check that it's not leaking user2's data
        resp_data = response.json()
        assert resp_data.get("id") != user2_id, "Should not return another user's data"
        assert resp_data.get("email") != email2, "Should not return another user's email"
