import uuid
import re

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
    assert resp.status_code in (200, 201), f"User registration failed: {resp.text}"
    data = resp.json()
    # The registration response follows the UserResponse schema:
    # { "user": { "email": ..., "token": ..., "username": ..., ... } }
    token = data["user"]["token"]
    return token


def _create_article(token, title, description="desc", body="body", tag_list=None):
    """Create an article and return its slug."""
    if tag_list is None:
        tag_list = []

    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": tag_list,
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns the slug at the top level:
    # { "slug": "...", "title": "...", ... }
    return data["slug"]


def _slug_base(title: str) -> str:
    """Derive the expected base slug from a title (lower‑case, spaces → hyphens)."""
    # Simplified transformation matching typical Conduit behaviour.
    return re.sub(r"\s+", "-", title.strip().lower())


def test_article_slug_uniqueness_random_suffix():
    """
    Verify that creating two articles with the same title yields distinct slugs
    that include a random suffix (i.e. the slug starts with the expected base
    followed by a hyphen and additional characters).
    """
    token = _register_user()

    title = "Unique Slug Test"
    slug1 = _create_article(token, title)
    slug2 = _create_article(token, title)

    # Assertion: slugs must be unique.
    assert slug1 != slug2, "Slugs are not unique"

    # Assertion: each slug should contain a random suffix.
    base = _slug_base(title)
    pattern = re.compile(rf"^{re.escape(base)}-.+$")
    assert pattern.match(slug1), f"Slug '{slug1}' does not contain expected random suffix"
    assert pattern.match(slug2), f"Slug '{slug2}' does not contain expected random suffix"
