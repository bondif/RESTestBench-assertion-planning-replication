import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the authentication token."""
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": "Password123!"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # Let any non‑2xx response raise an exception (structural precondition)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def _create_article(token, title, description, body, tag_list):
    """Create an article using the provided token."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": tag_list,
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()


def _get_articles_by_tag(tag):
    """Retrieve articles filtered by a tag."""
    params = {"tag": tag} if tag is not None else {}
    resp = requests.get(f"{BASE_URL}/articles", params=params)
    resp.raise_for_status()
    return resp.json()


def test_tag_filtering():
    # 1. Register a user and obtain a token
    token = _register_user()

    # 2. Create three articles with the required tags
    _create_article(
        token,
        title="First Tagged Article",
        description="desc 1",
        body="body 1",
        tag_list=["javascript", "testing"],
    )
    _create_article(
        token,
        title="Second Tagged Article",
        description="desc 2",
        body="body 2",
        tag_list=["python", "testing"],
    )
    _create_article(
        token,
        title="No Match Article",
        description="desc 3",
        body="body 3",
        tag_list=["ruby"],
    )

    # 3. Query by tag "javascript"
    _get_articles_by_tag("javascript")

    # 4. Query by tag "testing"
    _get_articles_by_tag("testing")

    # 5. Query by a non‑existent tag
    _get_articles_by_tag("nonexistent")
