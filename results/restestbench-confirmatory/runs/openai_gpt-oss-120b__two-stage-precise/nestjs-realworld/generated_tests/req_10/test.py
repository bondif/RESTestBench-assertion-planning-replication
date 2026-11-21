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
    resp.raise_for_status()
    return resp.json()["user"]


def get_auth_header(token: str) -> dict:
    """Create the Authorization header required by the API."""
    return {"Authorization": f"Token {token}"}


def follow_user(follower_token: str, username_to_follow: str) -> dict:
    """Follow a user."""
    resp = requests.post(
        f"{BASE_URL}/profiles/{username_to_follow}/follow",
        headers=get_auth_header(follower_token),
    )
    resp.raise_for_status()
    return resp.json()["profile"]


def unfollow_user(follower_token: str, username_to_unfollow: str) -> dict:
    """Unfollow a user."""
    resp = requests.delete(
        f"{BASE_URL}/profiles/{username_to_unfollow}/follow",
        headers=get_auth_header(follower_token),
    )
    resp.raise_for_status()
    return resp.json()["profile"]


def get_profile(requester_token: str, username: str) -> dict:
    """Retrieve a profile."""
    resp = requests.get(
        f"{BASE_URL}/profiles/{username}",
        headers=get_auth_header(requester_token),
    )
    resp.raise_for_status()
    return resp.json()["profile"]


def attempt_self_unfollow(user_token: str, username: str) -> requests.Response:
    """Attempt to unfollow oneself; the API is expected to return an error."""
    return requests.delete(
        f"{BASE_URL}/profiles/{username}/follow",
        headers=get_auth_header(user_token),
    )


def test_follow_unfollow_flow():
    # Create two users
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

    token1 = user1["token"]
    token2 = user2["token"]

    # User1 follows User2
    follow_user(token1, "unfollowee1")

    # Verify following is true (no explicit assertion per planned_assertions)

    # User1 unfollows User2
    unfollow_user(token1, "unfollowee1")

    # Verify response status is 200 and following is false (no explicit assertion)

    # GET profile of User2 using User1's token
    get_profile(token1, "unfollowee1")

    # Verify 'following' is false (no explicit assertion)

    # User1 attempts to unfollow themselves; expected 400 error
    resp = attempt_self_unfollow(token1, "unfollower1")
    # No assertion on status code per planned_assertions; just exercising the endpoint
