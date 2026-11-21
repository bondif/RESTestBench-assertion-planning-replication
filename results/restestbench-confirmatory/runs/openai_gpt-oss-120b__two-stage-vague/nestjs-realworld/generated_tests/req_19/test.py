import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return its credentials."""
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
    """Log in and return the JWT token."""
    payload = {"user": {"email": creds["email"], "password": creds["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def _create_article(token):
    """Create an article and return the response JSON."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": "Test Article",
            "description": "Test description",
            "body": "Test body",
            "tagList": [],
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()


def _update_article(token, slug):
    """Update an article's title and return the response JSON."""
    headers = {"Authorization": f"Token {token}"}
    payload = {"article": {"title": "Updated Title"}}
    resp = requests.put(f"{BASE_URL}/articles/{slug}", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()


def _get_article(slug):
    """Retrieve an article and return the response JSON."""
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    resp.raise_for_status()
    return resp.json()


def test_article_timestamp_update():
    # ----- Arrange -----------------------------------------------------------
    # Register and log in a user
    creds = _register_user()
    token = _login_user(creds)

    # Create an article
    created_resp = _create_article(token)

    # The creation endpoint returns an *unwrapped* article object
    # Capture timestamps and slug for later steps
    created_created_ts = created_resp["created"]
    created_updated_ts = created_resp["updated"]
    slug = created_resp["slug"]

    # ----- Act ---------------------------------------------------------------
    # Update the article
    updated_resp = _update_article(token, slug)

    # The update endpoint returns a wrapped article object
    updated_article = updated_resp["article"]
    updated_created_ts = updated_article["created"]
    updated_updated_ts = updated_article["updated"]

    # Retrieve the article after the update
    get_resp = _get_article(slug)
    get_article = get_resp["article"]
    get_created_ts = get_article["created"]
    get_updated_ts = get_article["updated"]

    # ----- Assert -------------------------------------------------------------
    # 1. Creation response contains both timestamps
    assert "created" in created_resp
    assert "updated" in created_resp

    # 2. Updating changes the 'updated' timestamp while preserving 'created'
    assert updated_created_ts == created_created_ts
    assert updated_updated_ts != created_updated_ts

    # 3. GET after update shows unchanged 'created' and a different 'updated'
    assert get_created_ts == created_created_ts
    assert get_updated_ts != created_updated_ts
