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
    """Register a new user and return the user object with token."""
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
    return data["user"]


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


def test_follow_and_unfollow_user():
    """
    Test that following a user updates the profile's following status correctly
    and that self-following is prevented.
    """
    # Generate unique usernames and emails
    user1_username = generate_unique_username()
    user1_email = generate_unique_email()
    user2_username = generate_unique_username()
    user2_email = generate_unique_email()
    
    # Register two users
    user1 = register_user(user1_username, user1_email)
    user2 = register_user(user2_username, user2_email)
    
    token1 = user1["token"]
    token2 = user2["token"]
    
    # Verify initial state: user1 is not following user2
    profile_response = get_profile(token1, user2_username)
    assert profile_response.status_code == 200, f"Failed to get profile: {profile_response.text}"
    profile_data = profile_response.json()
    assert "profile" in profile_data
    assert profile_data["profile"]["following"] == False, "User should not be following initially"
    
    # User1 follows user2
    follow_response = follow_user(token1, user2_username)
    assert follow_response.status_code in [200, 201], f"Follow failed: {follow_response.text}"
    follow_data = follow_response.json()
    assert "profile" in follow_data
    assert follow_data["profile"]["username"] == user2_username
    assert follow_data["profile"]["following"] == True, "Following status should be True after follow"
    
    # Verify the profile shows following=True when fetched by user1
    profile_response = get_profile(token1, user2_username)
    assert profile_response.status_code == 200
    profile_data = profile_response.json()
    assert profile_data["profile"]["following"] == True, "Profile should show following=True"
    
    # Verify that user2's profile shows following=False when fetched by user2 (self)
    profile_response_self = get_profile(token2, user2_username)
    assert profile_response_self.status_code == 200
    profile_data_self = profile_response_self.json()
    assert profile_data_self["profile"]["following"] == False, "Self-profile should show following=False"
    
    # Test that self-following is prevented
    self_follow_response = follow_user(token1, user1_username)
    # The API should either return an error or not change the following status
    # In most implementations, self-following is either rejected or ignored
    if self_follow_response.status_code in [200, 201]:
        # If it succeeds, verify that the following status for self is still False
        self_profile_response = get_profile(token1, user1_username)
        assert self_profile_response.status_code == 200
        self_profile_data = self_profile_response.json()
        assert self_profile_data["profile"]["following"] == False, "Self-following should not set following to True"
    else:
        # If it fails, that's also acceptable behavior for preventing self-following
        assert self_follow_response.status_code in [400, 401, 403, 404, 422], \
            f"Unexpected status code for self-follow: {self_follow_response.status_code}"
    
    # User1 unfollows user2
    unfollow_response = unfollow_user(token1, user2_username)
    assert unfollow_response.status_code == 200, f"Unfollow failed: {unfollow_response.text}"
    unfollow_data = unfollow_response.json()
    assert "profile" in unfollow_data
    assert unfollow_data["profile"]["username"] == user2_username
    assert unfollow_data["profile"]["following"] == False, "Following status should be False after unfollow"
    
    # Verify the profile shows following=False when fetched by user1
    profile_response = get_profile(token1, user2_username)
    assert profile_response.status_code == 200
    profile_data = profile_response.json()
    assert profile_data["profile"]["following"] == False, "Profile should show following=False after unfollow"
    
    # Verify that user2's profile still shows following=False when fetched by user2
    profile_response_self = get_profile(token2, user2_username)
    assert profile_response_self.status_code == 200
    profile_data_self = profile_response_self.json()
    assert profile_data_self["profile"]["following"] == False, "Self-profile should still show following=False"
    
    # Test that following again works
    follow_response2 = follow_user(token1, user2_username)
    assert follow_response2.status_code in [200, 201], f"Second follow failed: {follow_response2.text}"
    follow_data2 = follow_response2.json()
    assert follow_data2["profile"]["following"] == True, "Following status should be True after second follow"
    
    # Clean up: unfollow again
    unfollow_response2 = unfollow_user(token1, user2_username)
    assert unfollow_response2.status_code == 200
