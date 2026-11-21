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


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"]
    return data["user"]["token"]


def _get_profile(username: str, token: str = None) -> dict:
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    resp = requests.get(f"{BASE_URL}/profiles/{username}", headers=headers)
    assert resp.status_code == 200, f"Get profile failed: {resp.text}"
    data = resp.json()
    assert "profile" in data
    profile = data["profile"]
    # basic schema validation
    for field in ("username", "bio", "image", "following"):
        assert field in profile, f"Missing field {field} in profile"
    assert isinstance(profile["following"], bool)
    return profile


def _follow_user(username: str, token: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data
    profile = data["profile"]
    assert profile["following"] is True, "Profile following flag should be true after follow"
    return profile


def _unfollow_user(username: str, token: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.delete(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code == 200, f"Unfollow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data
    profile = data["profile"]
    assert profile["following"] is False, "Profile following flag should be false after unfollow"
    return profile


def test_profile_following_status():
    # ----- arrange: create two independent users -----
    pwd = "Password123!"
    user_a_name = f"userA-{uuid.uuid4().hex[:8]}"
    user_b_name = f"userB-{uuid.uuid4().hex[:8]}"
    user_a_email = f"{user_a_name}@example.com"
    user_b_email = f"{user_b_name}@example.com"

    user_a = _register_user(user_a_name, user_a_email, pwd)
    user_b = _register_user(user_b_name, user_b_email, pwd)

    token_a = _login_user(user_a_email, pwd)
    token_b = _login_user(user_b_email, pwd)

    # ----- act & assert: initial profile (no follow) -----
    profile = _get_profile(user_b_name, token=token_a)
    assert profile["following"] is False, "Initially, A should not follow B"

    # ----- act: A follows B -----
    _follow_user(user_b_name, token=token_a)

    # ----- assert: profile reflects following = true -----
    profile = _get_profile(user_b_name, token=token_a)
    assert profile["following"] is True, "After follow, A should see following=True for B"

    # ----- act: A unfollows B -----
    _unfollow_user(user_b_name, token=token_a)

    # ----- assert: profile reflects following = false again -----
    profile = _get_profile(user_b_name, token=token_a)
    assert profile["following"] is False, "After unfollow, A should see following=False for B"

    # ----- additional check: unauthenticated request always returns false -----
    profile_unauth = _get_profile(user_b_name)  # no token
    assert profile_unauth["following"] is False, "Unauthenticated request must report following=False"
