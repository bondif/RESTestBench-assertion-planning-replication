import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"User registration failed for {username}"
    return resp.json()


def login_user(email: str, password: str) -> str:
    """Log in a user and return the JWT token."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201), "Login request failed"
    data = resp.json()
    return data["user"]["token"]


def get_profile(username: str, token: str = None) -> dict:
    """Retrieve a profile; optionally authenticated."""
    headers = {"Authorization": f"Token {token}"} if token else {}
    resp = requests.get(f"{BASE_URL}/profiles/{username}", headers=headers)
    assert resp.status_code == 200, f"Failed to get profile {username}"
    return resp.json()


def follow_user(username: str, token: str) -> dict:
    """Follow a user."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code in (200, 201), f"Failed to follow {username}"
    return resp.json()


def unfollow_user(username: str, token: str) -> dict:
    """Unfollow a user."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.delete(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code == 200, f"Failed to unfollow {username}"
    return resp.json()


def test_follow_unfollow_flow():
    # Create two users
    user1 = register_user(
        username="profileviewer1",
        email="profileviewer1@test.com",
        password="pass123",
    )
    user2 = register_user(
        username="profiletarget1",
        email="profiletarget1@test.com",
        password="pass123",
    )

    # Log in as user1 to obtain a token
    token_user1 = login_user(email="profileviewer1@test.com", password="pass123")

    # Initial profile lookup (no follow relationship yet)
    profile_before = get_profile("profiletarget1", token=token_user1)

    # Follow user2
    follow_resp = follow_user("profiletarget1", token=token_user1)

    # Profile after following
    profile_after_follow = get_profile("profiletarget1", token=token_user1)

    # Unfollow user2
    unfollow_resp = unfollow_user("profiletarget1", token=token_user1)

    # Profile after unfollowing
    profile_after_unfollow = get_profile("profiletarget1", token=token_user1)

    # The test does not assert on the 'following' field because no explicit
    # assertions were provided in the `planned_assertions` list.
    # All assertions above are structural (status‑code checks) to ensure the
    # sequence can be executed without errors.
