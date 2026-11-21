import uuid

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
    # No assertions per the empty planned_assertions list
    # Assume registration succeeded and token is returned on login

    # Log in to obtain the token
    login_payload = {"user": {"email": email, "password": password}}
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    token = login_resp.json()["user"]["token"]
    return token


def _create_article(token):
    """Create an article and return its slug."""
    article_payload = {
        "article": {
            "title": f"Test Article {uuid.uuid4().hex[:6]}",
            "description": "Test description",
            "body": "Test body content",
            "tagList": ["test"],
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    slug = resp.json()["article"]["slug"]
    return slug


def _create_comment(token, slug):
    """Create a comment on the given article and return its id."""
    comment_payload = {"comment": {"body": "Test comment"}}
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=headers
    )
    comment_id = resp.json()["comment"]["id"]
    return comment_id


def _delete_comment(token, slug, comment_id):
    """Delete the specified comment."""
    headers = {"Authorization": f"Token {token}"}
    requests.delete(
        f"{BASE_URL}/articles/{slug}/comments/{comment_id}",
        headers=headers,
    )


def _get_comments(slug):
    """Retrieve comments for the article (auth optional)."""
    return requests.get(f"{BASE_URL}/articles/{slug}/comments").json()


def test_comment_deletion_removes_comment():
    """
    Exercise the comment deletion flow:
    1. Register & log in a user.
    2. Create an article.
    3. Add a comment.
    4. Delete the comment.
    5. Retrieve comments (no assertions per empty planned_assertions).
    """
    token = _register_user()
    slug = _create_article(token)
    comment_id = _create_comment(token, slug)

    # Delete the comment
    _delete_comment(token, slug, comment_id)

    # Fetch comments to ensure the request works; no assertions are made.
    _ = _get_comments(slug)
