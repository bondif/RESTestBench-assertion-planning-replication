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
    """Register a new user and return the user data."""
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
    return response.json()["user"]


def login_user(email, password="Test123!"):
    """Login an existing user and return the user data."""
    response = requests.post(
        f"{BASE_URL}/users/login",
        json={
            "user": {
                "email": email,
                "password": password
            }
        }
    )
    assert response.status_code == 200, f"Login failed: {response.text}"
    return response.json()["user"]


def follow_user(token, username):
    """Follow a user by username."""
    response = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"}
    )
    return response


def unfollow_user(token, username):
    """Unfollow a user by username."""
    response = requests.delete(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"}
    )
    return response


def get_profile(token, username):
    """Get a user's profile."""
    response = requests.get(
        f"{BASE_URL}/profiles/{username}",
        headers={"Authorization": f"Token {token}"}
    )
    return response


def test_unfollow_removes_follow_relationship_and_updates_profile():
    """
    Test that unfollowing a user:
    1. Returns a successful response with the profile
    2. The profile shows following=False
    3. The follow relationship is actually removed (verified by checking profile again)
    """
    # Generate unique usernames and emails
    follower_username = generate_unique_username()
    follower_email = generate_unique_email()
    followed_username = generate_unique_username()
    followed_email = generate_unique_email()
    
    password = "Test123!"
    
    # Register the follower
    follower = register_user(follower_username, follower_email, password)
    follower_token = follower["token"]
    
    # Register the user to be followed
    followed = register_user(followed_username, followed_email, password)
    
    # Step 1: Follower follows the other user
    follow_response = follow_user(follower_token, followed_username)
    assert follow_response.status_code in [200, 201], f"Follow failed: {follow_response.text}"
    
    # Verify the follow was successful by checking the profile
    profile_response = get_profile(follower_token, followed_username)
    assert profile_response.status_code == 200, f"Get profile failed: {profile_response.text}"
    profile_data = profile_response.json()["profile"]
    assert profile_data["following"] == True, f"Expected following to be True after follow, got {profile_data['following']}"
    assert profile_data["username"] == followed_username
    
    # Step 2: Follower unfollows the other user
    unfollow_response = unfollow_user(follower_token, followed_username)
    assert unfollow_response.status_code == 200, f"Unfollow failed: {unfollow_response.text}"
    
    # Verify the unfollow response contains the profile with following=False
    unfollow_profile = unfollow_response.json()["profile"]
    assert unfollow_profile["username"] == followed_username
    assert unfollow_profile["following"] == False, f"Expected following to be False after unfollow, got {unfollow_profile['following']}"
    assert unfollow_profile["bio"] is not None
    assert unfollow_profile["image"] is not None
    
    # Step 3: Verify the follow relationship is actually removed by checking the profile again
    profile_response_after = get_profile(follower_token, followed_username)
    assert profile_response_after.status_code == 200, f"Get profile after unfollow failed: {profile_response_after.text}"
    profile_after = profile_response_after.json()["profile"]
    assert profile_after["following"] == False, f"Expected following to be False after unfollow verification, got {profile_after['following']}"
    assert profile_after["username"] == followed_username
    
    # Step 4: Verify that the follower's own profile is not affected
    follower_profile_response = get_profile(follower_token, follower_username)
    assert follower_profile_response.status_code == 200
    follower_profile = follower_profile_response.json()["profile"]
    assert follower_profile["username"] == follower_username
    # A user cannot follow themselves, so following should be False
    assert follower_profile["following"] == False
