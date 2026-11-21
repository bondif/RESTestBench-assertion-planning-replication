import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> None:
    """Register a new user."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code in (200, 201), f"User registration failed: {resp.text}"


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT token (including the required 'Token ' prefix)."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    token = data["user"]["token"]
    return f"Token {token}"


def _follow_user(follower_token: str, target_username: str) -> None:
    """Make follower follow target (used to set up the unfollow scenario)."""
    headers = {"Authorization": follower_token}
    resp = requests.post(f"{BASE_URL}/profiles/{target_username}/follow", headers=headers)
    # The spec allows 200 or 201; we only need the request to succeed.
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"


def _unfollow_user(follower_token: str, target_username: str) -> requests.Response:
    """Send DELETE request to unfollow."""
    headers = {"Authorization": follower_token}
    return requests.delete(f"{BASE_URL}/profiles/{target_username}/follow", headers=headers)


def _get_profile(viewer_token: str, target_username: str) -> dict:
    """Retrieve a profile; returns the inner profile dict."""
    headers = {"Authorization": viewer_token}
    resp = requests.get(f"{BASE_URL}/profiles/{target_username}", headers=headers)
    assert resp.status_code == 200, f"Get profile failed: {resp.text}"
    return resp.json()["profile"]


def test_unfollow_removes_follow_relationship_and_is_idempotent():
    """
    Verify unfollow removes follow relationship and updates profile following status.
    Covers three claims:
    1. DELETE /profiles/{username}/follow returns 200 and following == false.
    2. Subsequent GET /profiles/{username} returns following == false.
    3. Unfollow when not following still returns following == false (idempotent).
    """
    # ----------------------------------------------------------------------
    # Setup: create two distinct users (follower and target)
    # ----------------------------------------------------------------------
    pwd = "Password123!"
    follower_username = f"user-{uuid.uuid4().hex[:8]}"
    follower_email = f"{follower_username}@example.com"
    target_username = f"user-{uuid.uuid4().hex[:8]}"
    target_email = f"{target_username}@example.com"

    _register_user(follower_username, follower_email, pwd)
    _register_user(target_username, target_email, pwd)

    follower_token = _login_user(follower_email, pwd)

    # ----------------------------------------------------------------------
    # Scenario 1: user follows then unfollows the target
    # ----------------------------------------------------------------------
    _follow_user(follower_token, target_username)

    # Unfollow – claim 1
    unfollow_resp = _unfollow_user(follower_token, target_username)
    assert unfollow_resp.status_code == 200, f"Unfollow response status {unfollow_resp.status_code}"
    profile_after_unfollow = unfollow_resp.json()["profile"]
    assert profile_after_unfollow["following"] is False, "following should be false after unfollow"

    # GET profile – claim 2
    profile_via_get = _get_profile(follower_token, target_username)
    assert profile_via_get["following"] is False, "following should remain false after GET"

    # ----------------------------------------------------------------------
    # Scenario 2: idempotent unfollow (already not following)
    # ----------------------------------------------------------------------
    idempotent_resp = _unfollow_user(follower_token, target_username)
    assert idempotent_resp.status_code == 200, f"Idempotent unfollow status {idempotent_resp.status_code}"
    idempotent_profile = idempotent_resp.json()["profile"]
    assert idempotent_profile["following"] is False, "following should be false for idempotent unfollow"
