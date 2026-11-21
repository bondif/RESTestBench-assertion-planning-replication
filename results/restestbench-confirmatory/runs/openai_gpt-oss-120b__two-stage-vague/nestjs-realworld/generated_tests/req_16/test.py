```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the JSON response."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code in (200, 201)
    return resp.json()


def _login_user(email: str, password: str) -> str:
    """Log in and return the JWT token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201)
    data = resp.json()
    return data["user"]["token"]


def _get_profile(username: str, token: str | None = None) -> dict:
    """GET a profile, optionally authenticated."""
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    resp = requests.get(f"{BASE_URL}/profiles/{username}", headers=headers)
    assert resp.status_code == 200
    return resp.json()["profile"]


def _follow_user(username: str, token: str) -> dict:
    """POST follow a user and return the profile payload."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code in (200, 201)
    return resp.json()["profile"]


def _unfollow_user(username: str, token: str) -> dict:
    """DELETE unfollow a user and return the profile payload."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.delete(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code == 200
    return resp.json()["profile"]


def test_profile_follow_status():
    """
    Verify profile returns correct following status based on follow relationship.

    Claims covered:
    1. GET /profiles/{username} returns 'following' false when not following.
    2. GET without authentication returns 'following' false.
    3. POST /profiles/{username}/follow returns profile with 'following' true.
    4. Subsequent GET returns 'following' true.
    5. DELETE /profiles/{username}/follow returns profile with 'following' false.
    6. Subsequent GET returns 'following' false.
    """

    # ----- Setup two distinct users -----
    pwd = "Password123!"
    user_a_name = f"user-a-{uuid.uuid4().hex[:8]}"
    user_b_name = f"user-b-{uuid.uuid4().hex[:8]}"
    user_a_email = f"{user_a_name}@example.com"
    user_b_email = f"{user_b_name}@example.com"

    _register_user(user_a_name, user_a_email, pwd)
    _register_user(user_b_name, user_b_email, pwd)

    token_a = _login_user(user_a_email, pwd)

    # ----- Initial state: not following -----
    profile = _get_profile(user_b_name, token=token_a)
    assert profile["following"] is False, "Initially the profile should not be followed"

    # ----- Unauthenticated GET should also report not following -----
    unauth_profile = _get_profile(user_b_name, token=None)
    # The spec marks 'following' as required, but the claim expects false (or omitted)
    # We assert it is False when present.
    assert unauth_profile.get("following") is False, (
        "Unauthenticated request should report following as false"
    )

    # ----- Follow the user -----
    followed_profile = _follow_user(user_b_name, token_a)
    assert followed_profile["following"] is True, (
        "POST /profiles/{username}/follow must return following true"
    )

    # ----- GET after follow -----
    profile_after_follow = _get_profile(user_b_name, token=token_a)
    assert profile_after_follow["following"] is True, (
        "GET after follow should report following true"
    )

    # ----- Unfollow the user -----
    unfollowed_profile = _unfollow_user(user_b_name, token=token_a)
    assert unfollowed_profile["following"] is False, (
        "DELETE /profiles/{username}/follow must return following false"
    )

    # ----- GET after unfollow -----
    profile_after_unfollow = _get_profile(user_b_name, token=token
