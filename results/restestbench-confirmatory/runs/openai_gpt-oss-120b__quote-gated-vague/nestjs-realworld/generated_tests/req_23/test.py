```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> None:
    """Register a new user."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, "User registration failed"


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), "User login failed"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Token not found in login response"
    return data["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str) -> str:
    """Create an article and return its slug."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers=headers,
    )
    assert resp.status_code in (200, 201), "Article creation failed"
    data = resp.json()
    assert "article" in data and "slug" in data["article"], "Slug missing in article response"
    return data["article"]["slug"]


def _get_feed(token: str, limit: int, offset: int) -> dict:
    """Fetch the feed with pagination parameters."""
    headers = {"Authorization": f"Token {token}"}
    params = {"limit": limit, "offset": offset}
    resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers, params=params)
    assert resp.status_code == 200, "Feed request failed"
    return resp.json()


def test_feed_pagination():
    """
    Verify that the articles feed supports pagination using `limit` and `offset` query parameters.
    """
    # ----- Arrange ---------------------------------------------------------
    unique_id = uuid.uuid4().hex
    username = f"testuser_{unique_id}"
    email = f"{username}@example.com"
    password = "Password123!"

    # Register and log in to obtain a token
    _register_user(username, email, password)
    token = _login_user(email, password)

    # Create three distinct articles so pagination can be observed
    slugs = []
    for i in range(3):
        title = f"Pagination Test Article {i} {uuid.uuid4().hex}"
        slug = _create_article(token, title, "desc", "body")
        slugs.append(slug)

    # ----- Act -------------------------------------------------------------
    # First page: limit=1, offset=0
    first_page = _get_feed(token, limit=1, offset=0)
    # Second page: limit=1, offset=1
    second_page = _get_feed(token, limit=1, offset=1)

    # ----- Assert -----------------------------------------------------------
    # Verify pagination structure and limit behavior
    assert "articles" in first_page, "Response missing 'articles' key"
    assert isinstance(first_page["articles"], list), "'articles' should be a list"
    assert len(first_page["articles"]) == 1,
