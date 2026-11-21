import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def register_user(username, email, password):
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"Failed to register user: {resp.text}"
    return resp.json()["user"]


def test_profile_following_status():
    # Generate unique identifiers
    unique_id = uuid.uuid4().hex[:8]
    user1_username = f"user1_{unique_id}"
    user1_email = f"user1_{unique_id}@example.com"
    user1_password = "password123"

    user2_username = f"user2_{unique_id}"
    user2_email = f"user2_{unique_id}@example.com"
    user2_password = "password123"

    # Register two users
    user1 = register_user(user1_username, user1_email, user1_password)
    user2 = register_user(user2_username, user2_email, user2_password)

    token1 = user1["token"]
    token2 = user2["token"]

    headers1 = {"Authorization": f"Token {token1}"}
    headers2 = {"Authorization": f"Token {token2}"}

    # 1. Initially, user1 has not followed user2.
    # Check profile of user2 as seen by user1.
    resp = requests.get(f"{BASE_URL}/profiles/{user2_username}", headers=headers1)
    assert resp.status_code == 200, f"Failed to get profile: {resp.text}"
    profile = resp.json()["profile"]
    assert profile["following"] is False, "Expected following to be False initially"

    # 2. User1 follows user2.
    resp = requests.post(f"{BASE_URL}/profiles/{user2_username}/follow", headers=headers1)
    assert resp.status_code in [200, 201], f"Failed to follow user: {resp.text}"
    
    # Check profile of user2 as seen by user1 again.
    resp = requests.get(f"{BASE_URL}/profiles/{user2_username}", headers=headers1)
    assert resp.status_code == 200, f"Failed to get profile: {resp.text}"
    profile = resp.json()["profile"]
    assert profile["following"] is True, "Expected following to be True after follow"

    # 3. User1 unfollows user2.
    resp = requests.delete(f"{BASE_URL}/profiles/{user2_username}/follow", headers=headers1)
    assert resp.status_code == 200, f"Failed to unfollow user: {resp.text}"

    # Check profile of user2 as seen by user1 again.
    resp = requests.get(f"{BASE_URL}/profiles/{user2_username}", headers=headers1)
    assert resp.status_code == 200, f"Failed to get profile: {resp.text}"
    profile = resp.json()["profile"]
    assert profile["following"] is False, "Expected following to be False after unfollow"
