```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    return resp.json()["user"]


def _login_user(email: str, password: str) -> str:
    """Log in and return the JWT token string."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    return resp.json()["user"]["token"]


def _follow_user(token: str, username_to_follow: str) -> dict:
    """Follow another user; returns the profile payload."""
    resp = requests.post(
        f"{BASE_URL}/profiles/{username_to_follow}/follow",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    return resp.json()["profile"]


def _create_article(token: str, title: str, description: str, body: str) -> str:
    """Create an article and return its slug."""
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    return resp.json()["article"]["slug"]


def _get_feed(token: str) -> list:
    """Retrieve the authenticated user's feed; returns the list of articles."""
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, f"Feed request failed: {resp.text}"
    return resp.json()["articles"]


def test_feed_returns_only_articles_from_followed_users():
    """
    Verify that the article feed endpoint returns only articles authored by users
    that the requesting user follows.
    """
    # ----------------------------------------------------------------------
    # Setup: create three distinct users
    # ----------------------------------------------------------------------
    pwd = "Password123!"

    user_a = {
        "username": f"user_a_{uuid.uuid4().hex[:8]}",
        "email": f"user_a_{uuid.uuid4().hex[:8]}@example.com",
        "password": pwd,
    }
    user_b = {
        "username": f"user_b_{uuid.uuid4().hex[:8]}",
        "email": f"user_b_{uuid.uuid4().hex[:8]}@example.com",
        "password": pwd,
    }
    user_c = {
        "username": f"user_c_{uuid.uuid4().hex[:8]}",
        "email": f"user_c_{uuid.uuid4().hex[:8]}@example.com",
        "password": pwd,
    }

    _register_user(**user_a)
    _register_user(**user_b)
    _register_user(**user_c)

    token_a = _login_user(user_a["email"], user_a["password"])
    token_b = _login_user(user_b["email"], user_b["password"])
    token_c
