import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the authentication token."""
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
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    data = resp.json()
    return data["user"]["token"]


def _create_article(token, title):
    """Create an article and return its slug."""
    payload = {
        "article": {
            "title": title,
            "description": "desc",
            "body": "body",
            "tagList": [],
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    return resp.json()["slug"]


def _get_articles(limit, offset):
    """Fetch articles with pagination parameters."""
    params = {"limit": limit, "offset": offset}
    resp = requests.get(f"{BASE_URL}/articles", params=params)
    assert resp.status_code == 200, f"Fetching articles failed: {resp.text}"
    return resp.json()["articles"]


def test_article_pagination_limit_offset():
    """
    Verify article pagination works correctly with limit and offset.
    The test creates three articles, then checks that fetching with
    different offset values returns the expected article slug.
    """
    token = _register_user()

    # Create three distinct articles and keep their slugs in creation order.
    slugs = []
    for i in range(3):
        title = f"Test Article {i} {uuid.uuid4().hex[:6]}"
        slug = _create_article(token, title)
        slugs.append(slug)

    # The API returns articles ordered by most recent first.
    # Expected order (newest first):
    expected_newest_first = list(reversed(slugs))

    # Offset 0 -> newest article
    articles = _get_articles(limit=1, offset=0)
    assert len(articles) == 1
    assert articles[0]["slug"] == expected_newest_first[0]

    # Offset 1 -> second newest article
    articles = _get_articles(limit=1, offset=1)
    assert len(articles) == 1
    assert articles[0]["slug"] == expected_newest_first[1]

    # Offset 2 -> oldest article
    articles = _get_articles(limit=1, offset=2)
    assert len(articles) == 1
    assert articles[0]["slug"] == expected_newest_first[2]
