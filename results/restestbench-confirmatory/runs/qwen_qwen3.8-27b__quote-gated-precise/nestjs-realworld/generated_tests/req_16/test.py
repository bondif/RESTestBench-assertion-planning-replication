import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_follow_status_lookup():
    # Create user1
    user1_payload = {
        "user": {
            "username": "profileviewer1",
            "email": "profileviewer1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user1_payload)
    assert resp.status_code == 201, f"Failed to create user1: {resp.text}"
    user1_data = resp.json()["user"]
    user1_token = user1_data["token"]

    # Create user2
    user2_payload = {
        "user": {
            "username": "profiletarget1",
            "email": "profiletarget1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user2_payload)
    assert resp.status_code == 201, f"Failed to create user2: {resp.text}"

    # Get profile of user2 using user1's token (before following)
    headers = {"Authorization": f"Token {user1_token}"}
    resp = requests.get(f"{BASE_URL}/profiles/profiletarget1", headers=headers)
    assert resp.status_code == 200, f"Failed to get profile before following: {resp.text}"
    profile_before = resp.json()["profile"]
    assert profile_before["following"] is False, "Expected 'following' to be False before following"

    # User1 follows user2
    resp = requests.post(f"{BASE_URL}/profiles/profiletarget1/follow", headers=headers)
    assert resp.status_code in [200, 201], f"Failed to follow user2: {resp.text}"

    # Get profile of user2 again using user1's token (after following)
    resp = requests.get(f"{BASE_URL}/profiles/profiletarget1", headers=headers)
    assert resp.status_code == 200, f"Failed to get profile after following: {resp.text}"
    profile_after = resp.json()["profile"]
    assert profile_after["following"] is True, "Expected 'following' to be True after following"
    assert profile_after["username"] == "profiletarget1", "Expected username to be 'profiletarget1'"

    # User1 unfollows user2
    resp = requests.delete(f"{BASE_URL}/profiles/profiletarget1/follow", headers=headers)
    assert resp.status_code == 200, f"Failed to unfollow user2: {resp.text}"

    # Get profile of user2 again using user1's token (after unfollowing)
    resp = requests.get(f"{BASE_URL}/profiles/profiletarget1", headers=headers)
    assert resp.status_code == 200, f"Failed to get profile after unfollowing: {resp.text}"
    profile_unfollowed = resp.json()["profile"]
    assert profile_unfollowed["following"] is False, "Expected 'following' to be False after unfollowing"
