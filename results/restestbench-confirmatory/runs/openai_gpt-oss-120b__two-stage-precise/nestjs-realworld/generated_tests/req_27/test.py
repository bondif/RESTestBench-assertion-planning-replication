import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # Claim: POST /users creates a new user and returns a UserResponse containing a valid JWT token.
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert "user" in data
    assert isinstance(data["user"], dict)
    assert "token" in data["user"]
    assert isinstance(data["user"]["token"], str) and data["user"]["token"]
    return data["user"]


def _create_article(token: str, title: str, description: str, body: str) -> dict:
    """Create an article using the provided auth token and return the parsed JSON response."""
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    # Claim: POST /articles creates an article and returns an UnwrappedArticleResponse that includes the article slug.
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert isinstance(data, dict)
    assert "slug" in data
    assert isinstance(data["slug"], str) and data["slug"]
    return data


def _get_feed(token: str) -> dict:
    """Retrieve the authenticated user's feed."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers)
    # Claim: GET /articles/feed returns a MultipleArticlesResponse where articlesCount equals 0 and the articles array is empty.
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    assert "articlesCount" in data
    assert data["articlesCount"] == 0
    assert "articles" in data
    assert isinstance(data["articles"], list) and not data["articles"]
    return data


def test_empty_feed_when_user_follows_no_one():
    # Unique identifiers to avoid collisions on repeated runs
    uid = uuid.uuid4().hex[:8]

    # Create user1 (who will not follow anyone)
    user1 = _register_user(
        username=f"emptyfeeduser1_{uid}",
        email=f"emptyfeeduser1_{uid}@test.com",
        password="pass123",
    )
    token1 = user1["token"]

    # Create user2 (author of an article)
    user2 = _register_user(
        username=f"emptyfeedauthor1_{uid}",
        email=f"emptyfeedauthor1_{uid}@test.com",
        password="pass123",
    )
    token2 = user2["token"]

    # User2 creates an article
    _create_article(
        token=token2,
        title="Article by User2",
        description="Description",
        body="Body content",
    )

    # User1 fetches their feed; should be empty because they follow no one
    _get_feed(token=token1)
