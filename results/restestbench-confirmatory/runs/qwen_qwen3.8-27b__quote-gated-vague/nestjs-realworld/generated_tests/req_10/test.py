import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"Registration failed: {resp.text}"
    return resp.json()["user"]


def test_unfollow_removes_follow_relationship_and_updates_profile_status():
    # Generate unique identifiers
    suffix = uuid.uuid4().hex[:8]
    follower_username = f"follower_{suffix}"
    follower_email = f"follower_{suffix}@example.com"
    follower_password = "password123"

    followed_username = f"followed_{suffix}"
    followed_email = f"followed_{suffix}@example.com"
    followed_password = "password123"

    # Register follower
    follower_user = _register_user(follower_username, follower_email, follower_password)
    follower_token = follower_user["token"]

    # Register followed user
    followed_user = _register_user(followed_username, followed_email, followed_password)

    # Follower follows the followed user
    follow_resp = requests.post(
        f"{BASE_URL}/profiles/{followed_username}/follow",
        headers={"Authorization": f"Token {follower_token}"},
    )
    assert follow_resp.status_code in (200, 201), f"Follow failed: {follow_resp.text}"
    follow_profile = follow_resp.json()["profile"]
    assert follow_profile["following"] is True, "Expected following to be True after follow"

    # Follower unfollows the followed user
    unfollow_resp = requests.delete(
        f"{BASE_URL}/profiles/{followed_username}/follow",
        headers={"Authorization": f"Token {follower_token}"},
    )
    assert unfollow_resp.status_code == 200, f"Unfollow failed: {unfollow_resp.text}"
    unfollow_profile = unfollow_resp.json()["profile"]

    # Assert that the unfollow operation removes the follow relationship
    # and updates the profile following status to False
    assert unfollow_profile["following"] is False, (
        "Expected following to be False after unfollow, "
        "indicating the follow relationship was removed and profile status updated"
    )
