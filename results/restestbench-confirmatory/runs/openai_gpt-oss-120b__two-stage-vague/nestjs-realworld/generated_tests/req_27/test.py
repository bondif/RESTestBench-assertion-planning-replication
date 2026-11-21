import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the credentials used."""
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
    resp.raise_for_status()  # ensure registration succeeded
    return {"email": email, "password": password}


def _login_user(creds):
    """Log in with the given credentials and return the JWT token."""
    payload = {"user": {"email": creds["email"], "password": creds["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    data = resp.json()
    # The token is inside the wrapped user object per the spec
    return data["user"]["token"]


def _get_feed(token):
    """Retrieve the authenticated user's feed."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers)
    return resp


def test_empty_feed_when_user_follows_nobody():
    """
    Verify that a newly registered user (who follows no one) receives an empty feed.
    """
    # Arrange: register and log in
    creds = _register_user()
    token = _login_user(creds)

    # Act: request the feed
    resp = _get_feed(token)

    # Assert: HTTP 200 and empty articles list with count 0
    assert resp.status_code == 200
    json_body = resp.json()
    assert "articles" in json_body
    assert isinstance(json_body["articles"], list)
    assert json_body["articles"] == []
    assert json_body.get("articlesCount") == 0
