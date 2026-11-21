import uuid
import requests

BASE_URL = "http://localhost:3000/api"


def _random_user():
    uid = uuid.uuid4().hex[:8]
    return {
        "username": f"user_{uid}",
        "email": f"user_{uid}@example.com",
        "password": "Password123!"
    }


def _create_user(user):
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": user}
    )
    resp.raise_for_status()
    return resp.json()["user"]


def _login_user(email, password):
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}}
    )
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def _follow_user(token, username):
    resp = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"}
    )
    resp.raise_for_status()
    return resp.json()["profile"]


def _unfollow_user(token, username):
    resp = requests.delete(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"}
    )
    resp.raise_for_status()
    return resp.json()["profile"]


def _get_profile(token, username):
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    resp = requests.get(
        f"{BASE_URL}/profiles/{username}",
        headers=headers
    )
    resp.raise_for_status()
    return resp.json()["profile"]


def test_profile_following_status():
    # Create two distinct users
    user_a = _random_user()
    user_b = _random_user()
    _create_user(user_a)
    _create_user(user_b)

    # Log in both users
    token_a = _login_user(user_a["email"], user_a["password"])
    token_b = _login_user(user_b["email"], user_b["password"])

    # Initially, A should not be following B
    profile_before = _get_profile(token_a, user_b["username"])
    assert profile_before["following"] is False

    # A follows B
    _follow_user(token_a, user_b["username"])

    # After following, the profile should indicate following = true
    profile_after = _get_profile(token_a, user_b["username"])
    assert profile_after["following"] is True

    # Clean up: A unfollows B (optional, ensures repeatable runs)
    _unfollow_user(token_a, user_b["username"])
