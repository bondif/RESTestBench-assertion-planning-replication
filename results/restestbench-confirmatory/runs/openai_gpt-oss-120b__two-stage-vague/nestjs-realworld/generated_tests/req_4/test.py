```python
import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _register_user(session: requests.Session, username: str, email: str, password: str) -> None:
    """Register a new user."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = session.post(f"{BASE_URL}/users", json=payload)
    resp.raise_for_status()  # registration must succeed for the test to be meaningful


def _login_user(session: requests.Session, email: str, password: str) -> str:
    """Log in and return the JWT token."""
    payload = {"user": {"email": email, "password": password}}
    resp = session.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    data = resp.json()
    # According to the spec the response is wrapped in a "user" object
    return data["user"]["token"]


def _create_article(
    session: requests.Session,
    token: str,
    title: str,
    description: str,
    body: str,
    tag_list: list | None = None,
) -> dict:
    """Create an article and return the parsed JSON (unwrapped response)."""
    headers = {"Authorization": f"Token {token}"}
    article_payload = {
        "title": title,
        "description": description,
        "body": body,
    }
    if tag_list:
        article_payload["tagList"] = tag_list
    payload = {"article": article_payload}
    resp = session.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # UnwrappedArticleResponse


def _update_article(
    session: requests.Session,
    token: str,
    slug: str,
    title: str,
    description: str,
    body: str,
) -> requests.Response:
    """Update an article via PUT /articles/{slug}."""
    headers = {"Authorization": f"Token {token}"}
    payload = {"article": {"title": title, "description": description, "body": body}}
    return session.put(f"{BASE_URL}/articles/{slug}", json=payload, headers=headers)


def test_update_article_preserves_slug_and_updates_fields():
    """
    Verify article update changes article fields and preserves slug.

    Assertions (from planned_assertions):
    1. Response status is 200 and returned article reflects the updates.
    2. The slug remains unchanged after the update.
    3. Updated title, description, and body differ from the original values.
    """
    session = requests.Session()

    # ----- Arrange: create a unique user and log in -----
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "Password123!"

    _register_user(session, username, email, password)
    token = _login_user(session, email, password)

    # ----- Arrange: create an article -----
    original_title = "Original Title"
    original_description = "Original description"
    original_body = "Original body content."
    article = _create_article(
        session,
        token,
        title=original_title,
        description=original_description,
        body=original_body,
    )
    slug = article["slug"]

    # ----- Act: update the article -----
    new_title = "Updated Title"
    new_description = "Updated description"
    new_body = "Updated body content."
    resp = _update_article(session, token, slug, new_title, new_description, new_body)
