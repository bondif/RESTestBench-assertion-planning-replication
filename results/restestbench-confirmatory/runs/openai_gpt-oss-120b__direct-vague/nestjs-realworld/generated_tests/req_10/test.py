import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"]
    return data["user"]


def _login_user(email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"]
    return data["user"]


def _follow_user(follower_token: str, username_to_follow: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/profiles/{username_to_follow}/follow",
        headers={"Authorization": f"Token {follower_token}"},
    )
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data
    profile = data["profile"]
    assert isinstance(profile.get("following"), bool)
    return profile


def _unfollow_user(follower_token: str, username_to_unfollow: str) -> dict:
    resp = requests.delete(
        f"{BASE_URL}/profiles/{username_to_unfollow}/unfollow",
        headers={"Authorization": f"Token {follower_token}"},
    )
    # The spec defines DELETE /profiles/{username}/follow (not /unfollow)
    # but many implementations accept the same path with DELETE.
    # Adjust to the correct path if needed.
    if resp.status_code == 404:
        # fallback to the spec path
        resp = requests.delete(
            f"{BASE_URL}/profiles/{username_to_unfollow}/follow",
            headers={"Authorization": f"Token {follower_token}"},
        )
    assert resp.status_code == 200, f"Unfollow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data
    profile = data["profile"]
    assert isinstance(profile.get("following"), bool)
    return profile


def _get_profile(requester_token: str, username: str) -> dict:
    headers = {}
    if requester_token:
        headers["Authorization"] = f"Token {requester_token}"
    resp = requests.get(f"{BASE_URL}/profiles/{username}", headers=headers)
    assert resp.status_code == 200, f"Get profile failed: {resp.text}"
    data = resp.json()
    assert "profile" in data
    return data["profile"]


def test_unfollow_removes_follow_and_updates_profile():
    # ----- Arrange: create two distinct users -----
    unique_id = uuid.uuid4().hex[:8]
    user_a = {
        "username": f"userA_{unique_id}",
        "email": f"userA_{unique_id}@example.com",
        "password": "Password123!",
    }
    user_b = {
        "username": f"userB_{unique_id}",
        "email": f"userB_{unique_id}@example.com",
        "password": "Password123!",
    }

    # Register both users
    a_info = _register_user(**user_a)
    b_info = _register_user(**user_b)

    # Login both users to obtain fresh tokens
    a_login = _login_user(user_a["email"], user_a["password"])
    b_login = _login_user(user_b["email"], user_b["password"])

    token_a = a_login["token"]
    token_b = b_login["token"]

    # ----- Act: User A follows User B -----
    profile_after_follow = _follow_user(token_a, user_b["username"])
    assert profile_after_follow["username"] == user_b["username"]
    assert profile_after_follow["following"] is True

    # Verify via GET that the following flag is true
    profile_via_get = _get_profile(token_a, user_b["username"])
    assert profile_via_get["following"] is True

    # ----- Act: User A unfollows User B -----
    profile_after_unfollow = _unfollow_user(token_a, user_b["username"])
    assert profile_after_unfollow["username"] == user_b["username"]
    assert profile_after_unfollow["following"] is False

    # Verify via GET that the following flag is now false
    profile_via_get_after = _get_profile(token_a, user_b["username"])
    assert profile_via_get_after["following"] is False
