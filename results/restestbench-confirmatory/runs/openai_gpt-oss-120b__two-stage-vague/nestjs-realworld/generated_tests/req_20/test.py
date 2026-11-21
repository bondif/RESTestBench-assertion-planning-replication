import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the authentication token."""
    user_data = {
        "user": {
            "username": f"user_{uuid.uuid4().hex[:8]}",
            "email": f"{uuid.uuid4().hex[:8]}@example.com",
            "password": "Password123!",
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_data)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def _create_article(token: str, title: str):
    """Create an article with the given title and return its slug."""
    article_payload = {
        "article": {
            "title": title,
            "description": "Test description",
            "body": "Test body",
            "tagList": [],
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    resp.raise_for_status()
    return resp.json()["slug"]


def _get_article(slug: str):
    """Retrieve an article by slug."""
    return requests.get(f"{BASE_URL}/articles/{slug}")


def test_article_slug_uniqueness():
    """
    Verify that creating two articles with the same title yields different slugs,
    and that each slug can be used to retrieve its article.
    """
    token = _register_user()

    # Use the same title for both articles
    common_title = "Unique Slug Test Title"

    slug1 = _create_article(token, common_title)
    slug2 = _create_article(token, common_title)

    # The slugs must be different, confirming a random suffix is added.
    assert slug1 != slug2, "Slugs should be unique even when titles are identical"

    # Both slugs should be usable to fetch their respective articles (200 OK).
    resp1 = _get_article(slug1)
    resp2 = _get_article(slug2)

    assert resp1.status_code == 200, f"GET /articles/{slug1} did not return 200"
    assert resp2.status_code == 200, f"GET /articles/{slug2} did not return 200"
