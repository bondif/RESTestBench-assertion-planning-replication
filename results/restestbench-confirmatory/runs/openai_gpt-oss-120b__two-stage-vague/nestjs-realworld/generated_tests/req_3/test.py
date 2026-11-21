import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_user():
    """Generate a unique username/email for test isolation."""
    uid = uuid.uuid4().hex[:8]
    return {
        "username": f"user_{uid}",
        "email": f"user_{uid}@example.com",
        "password": "Password123!",
    }


def _register_user(user):
    """Register a new user and return the JWT token."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": user},
    )
    assert resp.status_code == 201, "User registration should succeed"
    data = resp.json()
    # The spec wraps the user object under the "user" key.
    return data["user"]["token"]


def _create_article(token, title):
    """Create an article and return the slug from the response."""
    payload = {
        "article": {
            "title": title,
            "description": "Test description",
            "body": "Test body",
            "tagList": [],
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, "Article creation should succeed"
    data = resp.json()
    # UnwrappedArticleResponse returns fields at the top level.
    return data["slug"]


def _get_article(slug):
    """Retrieve an article by slug."""
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, "Fetching the article should succeed"
    return resp.json()["article"]


def test_article_creation_slug_and_retrieval():
    # ----- Arrange -----------------------------------------------------------
    user = _random_user()
    token = _register_user(user)

    title = "My Test Article Title"
    expected_slug = title.lower().replace(" ", "-")

    # ----- Act ---------------------------------------------------------------
    slug = _create_article(token, title)

    # ----- Assert ------------------------------------------------------------
    # Claim 1: slug is a URL‑friendly version of the title.
    assert slug == expected_slug, f"Expected slug '{expected_slug}', got '{slug}'"

    # Claim 2: retrieving the article by slug returns the original title.
    article = _get_article(slug)
    assert article["title"] == title, "Fetched article title should match the created title"
