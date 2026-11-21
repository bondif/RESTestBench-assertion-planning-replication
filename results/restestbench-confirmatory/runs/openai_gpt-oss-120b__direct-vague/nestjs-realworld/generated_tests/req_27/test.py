import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code in (200, 201), f"Unexpected status {resp.status_code} on register"
    data = resp.json()
    assert "user" in data, "Response missing 'user' key on registration"
    return data["user"]


def _login_user(email: str, password: str) -> str:
    """Log in and return the JWT token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 200, f"Unexpected status {resp.status_code} on login"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Login response missing token"
    return data["user"]["token"]


def test_empty_feed_when_user_follows_nobody():
    # ----- Arrange: create a fresh user -----
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"{username}@example.com"
    password = "Password123!"

    # Register the user
    user_info = _register_user(username, email, password)
    assert isinstance(user_info.get("username"), str)
    assert isinstance(user_info.get("email"), str)

    # Log in to obtain auth token
    token = _login_user(email, password)
    assert isinstance(token, str) and token

    # ----- Act: request the personalized feed -----
    feed_resp = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
    )

    # ----- Assert: feed is empty -----
    assert feed_resp.status_code == 200, f"Expected 200, got {feed_resp.status_code}"
    feed_json = feed_resp.json()

    # Verify response structure matches MultipleArticlesResponse
    assert "articles" in feed_json, "Missing 'articles' key in feed response"
    assert "articlesCount" in feed_json, "Missing 'articlesCount' key in feed response"

    # Verify types
    assert isinstance(feed_json["articles"], list), "'articles' should be a list"
    assert isinstance(feed_json["articlesCount"], int), "'articlesCount' should be int"

    # Verify empty content
    assert len(feed_json["articles"]) == 0, "Expected no articles in feed"
    assert feed_json["articlesCount"] == 0, "Expected articlesCount to be 0"
