import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_user():
    """Generate a unique user payload."""
    uid = uuid.uuid4().hex[:8]
    username = f"user_{uid}"
    email = f"{username}@example.com"
    password = "Password123!"
    return {
        "username": username,
        "email": email,
        "password": password,
    }


def _register_user(user):
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": user},
    )
    assert resp.status_code in (200, 201)
    return resp.json()["user"]


def _login_user(email, password):
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code == 200
    return resp.json()["user"]["token"]


def _follow(username, token):
    resp = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code in (200, 201)
    return resp.json()["profile"]


def _unfollow(username, token):
    resp = requests.delete(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200
    return resp.json()["profile"]


def _get_profile(username, token):
    resp = requests.get(
        f"{BASE_URL}/profiles/{username}",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200
    return resp.json()["profile"]


def test_unfollow_removes_follow_and_updates_profile():
    # Arrange: create two distinct users
    follower = _random_user()
    followee = _random_user()

    _register_user(follower)
    _register_user(followee)

    token = _login_user(follower["email"], follower["password"])

    # Act: follow the target user
    _follow(followee["username"], token)

    # Assert: profile shows following == True
    profile_after_follow = _get_profile(followee["username"], token)
    assert profile_after_follow["following"] is True

    # Act: unfollow the target user
    _unfollow(followee["username"], token)

    # Assert: profile shows following == False
    profile_after_unfollow = _get_profile(followee["username"], token)
    assert profile_after_unfollow["following"] is False
