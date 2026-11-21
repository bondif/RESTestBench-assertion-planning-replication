import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_unfollow_removes_follow_relationship_and_updates_profile_status():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    follower_username = f"follower_{unique_id}"
    followee_username = f"followee_{unique_id}"
    password = "password123"

    # Register follower
    follower_payload = {
        "user": {
            "username": follower_username,
            "email": f"{follower_username}@example.com",
            "password": password
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=follower_payload)
    assert resp.status_code == 201, f"Failed to register follower: {resp.text}"
    follower_token = resp.json()["user"]["token"]
    follower_headers = {"Authorization": f"Token {follower_token}"}

    # Register followee
    followee_payload = {
        "user": {
            "username": followee_username,
            "email": f"{followee_username}@example.com",
            "password": password
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=followee_payload)
    assert resp.status_code == 201, f"Failed to register followee: {resp.text}"

    # Follower follows followee
    follow_url = f"{BASE_URL}/profiles/{followee_username}/follow"
    resp = requests.post(follow_url, headers=follower_headers)
    assert resp.status_code in [200, 201], f"Failed to follow user: {resp.text}"
    
    # Verify following status is true
    profile_resp = requests.get(f"{BASE_URL}/profiles/{followee_username}", headers=follower_headers)
    assert profile_resp.status_code == 200, f"Failed to get profile: {profile_resp.text}"
    profile_data = profile_resp.json()["profile"]
    assert profile_data["following"] is True, "Following status should be true after follow"

    # Follower unfollows followee
    resp = requests.delete(follow_url, headers=follower_headers)
    assert resp.status_code == 200, f"Failed to unfollow user: {resp.text}"
    
    # Verify following status is false
    profile_resp = requests.get(f"{BASE_URL}/profiles/{followee_username}", headers=follower_headers)
    assert profile_resp.status_code == 200, f"Failed to get profile after unfollow: {profile_resp.text}"
    profile_data = profile_resp.json()["profile"]
    assert profile_data["following"] is False, "Following status should be false after unfollow"
