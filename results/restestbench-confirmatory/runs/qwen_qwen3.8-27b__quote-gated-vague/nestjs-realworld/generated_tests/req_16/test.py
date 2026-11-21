import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"
    return resp.json()["user"]


def test_profile_following_status_reflects_follow_relationship():
    # Generate unique identifiers to avoid collisions
    suffix = uuid.uuid4().hex[:8]
    user1_username = f"user1_{suffix}"
    user1_email = f"user1_{suffix}@example.com"
    user1_password = "password123"

    user2_username = f"user2_{suffix}"
    user2_email = f"user2_{suffix}@example.com"
    user2_password = "password123"

    # Register two users
    user1 = _register_user(user1_username, user1_email, user1_password)
    user2 = _register_user(user2_username, user2_email, user2_password)

    token1 = user1["token"]
    token2 = user2["token"]

    # Initially, user1 should not be following user2
    resp = requests.get(
        f"{BASE_URL}/profiles/{user2_username}",
        headers={"Authorization": f"Token {token1}"}
    )
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    profile = resp.json()["profile"]
    assert profile["following"] is False, "Expected following to be False before follow"

    # User1 follows user2
    resp = requests.post(
        f"{BASE_URL}/profiles/{user2_username}/follow",
        headers={"Authorization": f"Token {token1}"}
    )
    assert resp.status_code in [200, 201], f"Expected 200 or 201, got {resp.status_code}: {resp.text}"

    # Now, user1 should be following user2
    resp = requests.get(
        f"{BASE_URL}/profiles/{user2_username}",
        headers={"Authorization": f"Token {token1}"}
    )
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    profile = resp.json()["profile"]
    assert profile["following"] is True, "Expected following to be True after follow"

    # User1 unfollows user2
    resp = requests.delete(
        f"{BASE_URL}/profiles/{user2_username}/follow",
        headers={"Authorization": f"Token {token1}"}
    )
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"

    # Now, user1 should not be following user2 again
    resp = requests.get(
        f"{BASE_URL}/profiles/{user2_username}",
        headers={"Authorization": f"Token {token1}"}
    )
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    profile = resp.json()["profile"]
    assert profile["following"] is False, "Expected following to be False after unfollow"
