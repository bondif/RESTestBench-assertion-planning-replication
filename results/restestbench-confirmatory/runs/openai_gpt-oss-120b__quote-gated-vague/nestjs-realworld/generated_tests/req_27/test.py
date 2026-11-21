import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the auth token."""
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "Password123!"

    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }

    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code in (200, 201), f"Unexpected status {resp.status_code}"
    data = resp.json()
    # The token is returned in the wrapped user object
    return data["user"]["token"]


def _login_user(email, password):
    """Log in an existing user and return the auth token."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201), f"Unexpected status {resp.status_code}"
    return resp.json()["user"]["token"]


def _get_feed(token):
    """Retrieve the authenticated user's feed."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers)
    return resp


def test_empty_feed_when_user_follows_nobody():
    """
    Verify that the feed returned for a user who follows nobody is empty.
    """
    # Register a fresh user (by default follows nobody)
    token = _register_user()

    # Fetch the feed for this user
    resp = _get_feed(token)

    # Basic response sanity (required to exercise the operation)
    assert resp.status_code == 200, f"Expected 200 OK, got {resp.status_code}"
    data = resp.json()

    # Planned assertion: the feed should be empty
    assert isinstance(data.get("articles"), list), "'articles' should be a list"
    assert len(data["articles"]) == 0, "Expected empty articles list"
    assert data.get("articlesCount") == 0, "Expected articlesCount to be 0"
