```python
import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Response missing 'user' key"
    return data["user"]


def login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Login response malformed"
    return data["user"]["token"]


def auth_headers(token: str) -> dict:
    return {"Authorization": f"Token {token}"}


def get_profile(username: str, token: str) -> dict:
    resp = requests.get(
        f"{BASE_URL}/profiles/{username}", headers=auth_headers(token)
    )
    assert resp.status_code == 200, f"Get profile failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Profile response missing 'profile' key"
    return data["profile"]


def follow_user(target_username: str, token: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/profiles/{target_username}/follow", headers=auth_headers(token)
    )
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Follow response missing 'profile' key"
    return data["profile"]


def unfollow_user(target_username: str, token: str) -> dict:
    resp = requests.delete(
        f"{BASE_URL}/profiles/{target_username}/follow", headers=auth_headers(token)
    )
    assert resp.status_code == 200, f"Unfollow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Unfollow response missing 'profile' key"
    return data["profile"]


def test_unfollow_flow():
    # Create users
    user1 = register_user(
        username="unfollower1",
        email="unfollower1@test.com",
        password="pass123",
    )
    user2 = register_user(
        username="unfollowee1",
        email="unfollowee1@test.com",
        password="pass123",
    )

    # Login users
    token1 = login_user(email="unfollower1@test.com", password="pass123")
    token2 = login_user(email="unfollowee1@test.com", password="pass123")

    # User1 follows User2
    profile_after_follow = follow_user("unfollowee1", token1)
    assert profile_after_follow["username"] == "unfollowee1"
    assert isinstance(profile_after_follow["following"], bool)
    assert profile_after_follow["following"] is True

    # User1 unfollows User2
    profile_after_unfollow = unfollow_user("unfollowee1", token1)
    assert profile_after_unfollow["username"] == "unfollowee1"
    assert isinstance(profile_after_unfollow["following"], bool)
    assert profile_after_unfollow["following"] is False

    # GET profile of User2 as User1, should show following = false
    profile_get = get_profile("unfollowee1", token1)
    assert profile_get["username"] == "unfollowee1"
    assert isinstance(profile_get["following"], bool)
    assert profile_get["following"] is False

    # User1 attempts to unfollow themselves – should be a client error (400)
    resp_self_unfollow = requests.delete(
        f"{BASE_URL}/profiles/unfollower1/follow", headers=auth_headers(token1)
    )
    assert resp_self_unfollow.status_code == 400
