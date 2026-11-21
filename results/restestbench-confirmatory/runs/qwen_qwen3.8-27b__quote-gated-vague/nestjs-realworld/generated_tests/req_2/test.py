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


def test_follow_updates_status_and_prevents_self_follow():
    # Generate unique identifiers
    unique = uuid.uuid4().hex[:8]
    user1_username = f"user1_{unique}"
    user1_email = f"user1_{unique}@example.com"
    user1_password = "password123"

    user2_username = f"user2_{unique}"
    user2_email = f"user2_{unique}@example.com"
    user2_password = "password123"

    # Register two users
    user1 = _register_user(user1_username, user1_email, user1_password)
    user2 = _register_user(user2_username, user2_email, user2_password)

    token1 = user1["token"]
    token2 = user2["token"]

    headers1 = {"Authorization": f"Token {token1}"}
    headers2 = {"Authorization": f"Token {token2}"}

    # 1. Verify following a user updates the profile following status correctly
    # User1 follows User2
    follow_resp = requests.post(
        f"{BASE_URL}/profiles/{user2_username}/follow",
        headers=headers1
    )
    assert follow_resp.status_code in [200, 201], f"Expected 200 or 201, got {follow_resp.status_code}: {follow_resp.text}"
    
    profile_after_follow = follow_resp.json()["profile"]
    assert profile_after_follow["following"] is True, "Expected following to be True after follow"

    # Verify by fetching the profile again
    get_profile_resp = requests.get(
        f"{BASE_URL}/profiles/{user2_username}",
        headers=headers1
    )
    assert get_profile_resp.status_code == 200, f"Expected 200, got {get_profile_resp.status_code}: {get_profile_resp.text}"
    profile_check = get_profile_resp.json()["profile"]
    assert profile_check["following"] is True, "Expected following to be True when checking profile"

    # 2. Verify the system prevents self-following
    # User1 tries to follow themselves
    self_follow_resp = requests.post(
        f"{BASE_URL}/profiles/{user1_username}/follow",
        headers=headers1
    )
    
    # The API should prevent self-following. 
    # Common behaviors: return an error (400, 422, etc.) or return the profile with following=False.
    # Based on the requirement "prevents self-following", we expect it not to succeed in setting following=True for self.
    # If it returns 200/201, the following status should be False.
    # If it returns an error, that's also acceptable as "prevention".
    
    if self_follow_resp.status_code in [200, 201]:
        profile_self = self_follow_resp.json()["profile"]
        assert profile_self["following"] is False, "Expected following to be False for self-follow"
    else:
        # If it returns an error, that's fine, it prevented the action.
        pass

    # Cleanup: Unfollow to leave clean state (optional but good practice)
    unfollow_resp = requests.delete(
        f"{BASE_URL}/profiles/{user2_username}/follow",
        headers=headers1
    )
    # We don't strictly assert on cleanup, but it's part of the flow.
