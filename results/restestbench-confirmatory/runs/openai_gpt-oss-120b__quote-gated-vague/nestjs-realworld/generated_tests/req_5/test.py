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
    assert resp.status_code in (200, 201), f"User registration failed: {resp.text}"
    data = resp.json()
    return data["user"]["token"]


def _create_article(token):
    """Create an article and return its slug."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": "Test Article",
            "description": "Test description",
            "body": "Test body content",
            "tagList": [],
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    data = resp.json()
    # The response schema for creation is UnwrappedArticleResponse which contains "slug"
    return data["slug"]


def _delete_article(token, slug):
    """Delete the article identified by slug."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert resp.status_code == 200, f"Article deletion failed: {resp.text}"
    return resp


def _get_article(slug):
    """Attempt to retrieve an article by slug."""
    return requests.get(f"{BASE_URL}/articles/{slug}")


def test_article_deletion_removes_article():
    """
    Verify that after deleting an article it can no longer be retrieved.
    """
    # Arrange: register a user and obtain a token
    token = _register_user()

    # Act: create an article, then delete it
    slug = _create_article(token)
    _delete_article(token, slug)

    # Assert: the article is no longer accessible
    get_resp = _get_article(slug)
    assert get_resp.status_code != 200, (
        f"Expected article '{slug}' to be absent after deletion, "
        f"but GET returned status {get_resp.status_code}"
    )
