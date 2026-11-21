import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the credentials used."""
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
    return {"username": username, "email": email, "password": password}


def _login_user(creds):
    """Log in with the given credentials and return the JWT token."""
    payload = {"user": {"email": creds["email"], "password": creds["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    data = resp.json()
    # The token is inside the "user" object according to the spec
    return data["user"]["token"]


def _create_article(token):
    """Create a simple article and return its slug."""
    payload = {
        "article": {
            "title": "Initial Title",
            "description": "Initial description",
            "body": "Initial body",
            "tagList": [],
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly, including "slug"
    return data["slug"]


def _get_article(slug):
    """Retrieve an article by slug."""
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    resp.raise_for_status()
    return resp.json()["article"]


def _update_article(token, slug):
    """Update the article's title."""
    payload = {"article": {"title": "Updated Title"}}
    headers = {"Authorization": f"Token {token}"}
    resp = requests.put(f"{BASE_URL}/articles/{slug}", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()["article"]


def test_article_updated_timestamp_changes():
    """
    Verify article updated timestamp changes on update but created timestamp remains unchanged.
    """
    # ----- Arrange ---------------------------------------------------------
    creds = _register_user()
    token = _login_user(creds)

    slug = _create_article(token)

    # Get timestamps before update
    article_before = _get_article(slug)
    created_before = article_before["created"]
    updated_before = article_before["updated"]

    # ----- Act -------------------------------------------------------------
    _update_article(token, slug)

    # Get timestamps after update
    article_after = _get_article(slug)
    created_after = article_after["created"]
    updated_after = article_after["updated"]

    # ----- Assert -----------------------------------------------------------
    # The created timestamp should stay the same
    assert created_before == created_after, "Created timestamp changed after update"

    # The updated timestamp should change
    assert updated_before != updated_after, "Updated timestamp did not change after update"
