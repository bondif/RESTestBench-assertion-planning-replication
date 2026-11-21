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
    assert resp.status_code == 201, f"Expected 201 for user registration, got {resp.status_code}: {resp.text}"
    return resp.json()["user"]


def test_follow_user_and_prevent_self_follow():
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

    # 1. User1 follows User2
    follow_resp = requests.post(
        f"{BASE_URL}/profiles/{user2_username}/follow",
        headers={"Authorization": f"Token {token1}"}
    )
    assert follow_resp.status_code in [200, 201], f"Expected 200 or 201 for follow, got {follow_resp.status_code}: {follow_resp.text}"
    
    profile_data = follow_resp.json()["profile"]
    assert profile_data["following"] is True, f"Expected 'following' to be True after follow, got {profile_data['following']}"

    # 2. User1 attempts to follow themselves
    self_follow_resp = requests.post(
        f"{BASE_URL}/profiles/{user1_username}/follow",
        headers={"Authorization": f"Token {token1}"}
    )
    assert self_follow_resp.status_code == 422, f"Expected 422 for self-follow, got {self_follow_resp.status_code}: {self_follow_resp.text}"

    # 3. Verify User1's profile shows they are not following themselves
    # We can check this by getting User1's profile as User2 (or User1, but usually 'following' is relative to the viewer)
    # The requirement says: "After attempting to follow oneself, the 'following' field in the profile response remains false."
    # This implies we should check the profile of the user who attempted to follow themselves, likely from their own perspective or another's.
    # Let's get User1's profile as User1.
    get_profile_resp = requests.get(
        f"{BASE_URL}/profiles/{user1_username}",
        headers={"Authorization": f"Token {token1}"}
    )
    assert get_profile_resp.status_code == 200, f"Expected 200 for get profile, got {get_profile_resp.status_code}: {get_profile_resp.text}"
    
    my_profile = get_profile_resp.json()["profile"]
    assert my_profile["following"] is False, f"Expected 'following' to be False for self-profile, got {my_profile['following']}"
