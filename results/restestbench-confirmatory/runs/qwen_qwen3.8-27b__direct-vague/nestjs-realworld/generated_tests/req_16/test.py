```python
import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def register_user(username, email, password="Test123!"):
    """Register a new user and return the token."""
    response = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password
            }
        }
    )
    assert response.status_code == 201, f"Registration failed: {response.text}"
    data = response.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"]


def get_profile(username, token=None):
    """Get a user's profile."""
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    response = requests.get(
        f"{BASE_URL}/profiles/{username}",
        headers=headers
    )
    return response


def follow_user(username, token):
    """Follow a user."""
    headers = {"Authorization": f"Token {token}"}
    response = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers=headers
    )
    return response


def unfollow_user(username, token):
    """Unfollow a user."""
    headers = {"Authorization": f"Token {token}"}
    response = requests.delete(
        f"{BASE_URL}/profiles/{username}/follow",
        headers=headers
    )
    return response


def test_profile_following_status():
    """
    Verify that the profile endpoint returns the correct 'following' status
    based on the follow relationship between two users.
    
    Scenario:
    1. Create two users: user_a and user_b
    2. Initially, user_a should NOT be following user_b (following=False)
    3. user_a follows user_b
    4. After following, user_a's view of user_b's profile should show following=True
    5. user_b's view of user_a's profile should still show following=False (user_b doesn't follow user_a)
    6. user_a unfollows user_b
    7. After unfollowing, user_a's view of user_b's profile should show following=False again
    """
    # Generate unique usernames and emails
    username_a = generate_unique_username()
    username_b = generate_unique_username()
    email_a = generate_unique_email()
    email_b = generate_unique_email()
    password = "Test123!"

    # Step 1: Register both users
    token_a = register_user(username_a, email_a, password)
    token_b = register_user(username_b, email_b, password)

    # Step 2: Verify initial state - user_a is NOT following user_b
    response = get_profile(username_b, token_a)
    assert response.status_code == 200, f"Failed to get profile: {response.text}"
    profile_data = response.json()
    assert "profile" in profile_data
    assert profile_data["profile"]["username"] == username_b
    assert profile_data["profile"]["following"] is False, \
        f"Expected following=False initially, but got {profile_data['profile']['following']}"

    # Also verify user_b is NOT following user_a
    response = get_profile(username_a, token_b)
    assert response.status_code == 200
    profile_data = response.json()
    assert profile_data["profile"]["username"] == username_a
    assert profile_data["profile"]["following"] is False, \
        f"Expected following=False initially for user_b viewing user_a, but got {profile_data['profile']['following']}"

    # Step 3: user_a follows user_b
    response = follow_user(username_b, token_a)
    assert response.status_code in [200, 201], f"Follow failed: {response.text}"
    follow_data = response.json()
    assert "profile" in follow_data
    assert follow_data["profile"]["username"] == username_b
    assert follow_data["profile"]["following"] is True, \
        f"Expected following=True after follow, but got {follow_data['profile']['following']}"

    # Step 4: Verify user_a's view of user_b's profile shows following=True
    response = get_profile(username_b, token_a)
    assert response.status_code == 200
    profile_data = response.json()
    assert profile_data["profile"]["username"] == username_b
    assert profile_data["profile"]["following"] is True, \
        f"Expected following=True after user_a follows user_b, but got {profile_data['profile']['following']}"

    # Step 5: Verify user_b's view of user_a's profile still shows following=False
    # (user_b has not followed user_a)
    response = get_profile(username_a, token_b)
    assert response.status_code == 200
    profile_data = response.json()
    assert profile_data["profile"]["username"] == username_a
    assert profile_data["profile"]["following"] is False, \
        f"Expected following=False for user_b viewing user_a (user_b hasn't followed user_a), but got {profile_data['profile']['following']}"

    # Step 6: user_a unfollows user_b
    response = unfollow_user(username_b, token_a)
    assert response.status_code == 200, f"Unfollow failed: {response.text}"
    unfollow_data = response.json()
    assert "profile" in unfollow_data
    assert unfollow_data["profile"]["username"] == username_b
    assert unfollow_data["profile"]["following"] is False, \
        f"Expected following=False after unfollow, but got {unfollow_data['profile']['following']}"

    # Step 7: Verify user_a's view of user_b's profile shows following=False again
    response = get_profile(username_b, token_a)
    assert response.status_code == 200
    profile_data = response.json()
    assert profile_data["profile"]["username"] == username_b
    assert profile_data["profile"]["following"] is False, \
        f"Expected following=False after unfollow, but got {profile_data['profile']['following']}"

    # Additional verification: Check that the profile structure is correct
    # Verify all required fields are present in the profile
    response = get_profile(username_b, token_a)
    assert response.status_code == 200
    profile
