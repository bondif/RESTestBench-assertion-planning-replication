```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the user dict (including token)."""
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
    assert "user" in data, "Response missing 'user' key"
    user = data["user"]
    for field in ("username", "email", "token"):
        assert field in user, f"User response missing '{field}'"
        assert isinstance(user[field], str), f"'{field}' should be a string"
    assert user["username"] == username
    assert user["email"] == email
    return user


def _create_article(token, title, description, body, tag_list=None):
    """Create an article and return the creation response JSON."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    if tag_list:
        payload["article"]["tagList"] = tag_list

    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code in (200, 201), f"Unexpected status {resp.status_code}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly (no wrapper)
    for field in ("slug", "title", "description", "body", "tagList", "created", "updated", "favoriteCount", "comments"):
        assert field in data, f"Create article response missing '{field}'"
    assert isinstance(data["slug"], str) and data["slug"], "Slug must be a non‑empty string"
    assert data["title"] == title
    assert data["description"] == description
    assert data["body"] == body
    assert isinstance(data["tagList"], list), "tagList must be a list"
    if tag_list:
        assert data["tagList"] == tag_list
    assert isinstance(data["favoriteCount"], int), "favoriteCount must be int"
    assert isinstance(data["comments"], list), "comments must be a list"
    return data


def _get_article(slug, token=None):
    """Retrieve an article by slug; optionally authenticated."""
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    resp = requests.get(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert resp.status_code == 200, f"GET article failed with status {resp.status_code}"
    data = resp.json()
    assert "article" in data, "Response missing 'article' key"
    article = data["article"]
    # Verify required fields exist
    for field in ("slug", "title", "description", "body", "tagList", "created", "updated", "favorited", "favoriteCount", "author"):
        assert field in article, f"Article missing '{field}'"
    return article


def test_article_creation_associates_author():
    # 1. Register a new user
    user = _register_user()
    token = user["token"]
    username = user["username"]

    # 2. Create a new article as that user
    title = "Test Article " + uuid.uuid4().hex[:6]
    description = "Integration test article description"
    body = "This is the body of the test article."
    tags = ["testing", "pytest"]
    created = _create_article(token, title, description, body, tag_list=tags)

    slug = created["slug"]
    assert isinstance(slug, str) and slug, "Slug should be a non‑empty string"

    # 3. Retrieve the article and verify the author matches the creator
    article = _get_article(slug, token=token)

    assert article["slug"] == slug, "Returned article slug does not match created slug"
    assert article["title"] == title, "Returned article title does not match"
    assert article["description"] == description, "Returned article description does not match"
    assert article["body"] == body, "Returned article body does not match"
    assert article["tagList"] == tags, "
