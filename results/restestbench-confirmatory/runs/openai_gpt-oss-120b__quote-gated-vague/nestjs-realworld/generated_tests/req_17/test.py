import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the username and auth token."""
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
    token = data["user"]["token"]
    return username, token


def _create_article(token):
    """Create an article and return its slug."""
    payload = {
        "article": {
            "title": "Test Article",
            "description": "Testing author association",
            "body": "This is the body of the test article.",
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    data = resp.json()
    slug = data["slug"]
    return slug


def _get_article(slug, token):
    """Retrieve an article by slug."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert resp.status_code == 200, f"Fetching article failed: {resp.text}"
    return resp.json()["article"]


def test_article_creation_associates_author():
    """
    Verify that an article created by a user is associated with that user as the author.
    """
    # Arrange: register a user and obtain a token
    username, token = _register_user()

    # Act: create an article
    slug = _create_article(token)

    # Assert: the article's author username matches the creator's username
    article = _get_article(slug, token)
    assert article["author"]["username"] == username
