import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the credentials."""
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
    resp.raise_for_status()
    return {"email": email, "password": password}


def _login_user(creds):
    """Log in with the given credentials and return the JWT token."""
    payload = {"user": {"email": creds["email"], "password": creds["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def _create_article(token):
    """Create a simple article and return its slug."""
    payload = {
        "article": {
            "title": f"Test Article {uuid.uuid4().hex[:6]}",
            "description": "Test description",
            "body": "Test body content",
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()["article"]["slug"]


def _create_comment(token, slug):
    """Create a comment on the given article slug."""
    payload = {"comment": {"body": "This is a test comment"}}
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments", json=payload, headers=headers
    )
    resp.raise_for_status()
    return resp.json()["comment"]["id"]


def _get_comments(slug):
    """Retrieve comments for the given article slug."""
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    resp.raise_for_status()
    return resp.json()["comments"]


def test_create_and_retrieve_comment():
    # Register and log in
    creds = _register_user()
    token = _login_user(creds)

    # Create an article
    slug = _create_article(token)

    # Add a comment to the article
    comment_id = _create_comment(token, slug)

    # Retrieve comments for the article
    comments = _get_comments(slug)

    # No explicit assertions are made because the planned_assertions list is empty.
    # The test simply exercises the comment creation and retrieval workflow.
    # The variables `comment_id` and `comments` are kept to ensure the calls succeed.
