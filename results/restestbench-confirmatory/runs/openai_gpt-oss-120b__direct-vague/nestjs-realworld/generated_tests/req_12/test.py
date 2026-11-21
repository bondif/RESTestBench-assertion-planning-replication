```python
import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Token missing in login response"
    return data["user"]["token"]


def _create_article(token: str, article: dict) -> str:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": article},
        headers=headers,
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly, not under an "article" key
    for field in ("slug", "title", "description", "body", "tagList"):
        assert field in data, f"Missing field '{field}' in article creation response"
    return data["slug"]


def test_filter_articles_by_tag():
    # ----- Arrange -----------------------------------------------------------
    # Unique user credentials
    uniq = uuid.uuid4().hex[:8]
    username = f"user_{uniq}"
    email = f"{username}@example.com"
    password = "Password123!"

    # Register and obtain auth token
    _register_user(username, email, password)
    token = _login_user(email, password)

    # Unique tags for the test
    target_tag = f"tag_{uuid.uuid4().hex[:8]}"
    other_tag = f"othertag_{uuid.uuid4().hex[:8]}"

    # Create first article with the target tag
    article1 = {
        "title": "Article With Target Tag",
        "description": "desc 1",
        "body": "body 1",
        "tagList": [target_tag],
    }
    slug_target = _create_article(token, article1)

    # Create second article with a different tag
    article2 = {
        "title": "Article With Other Tag",
        "description": "desc 2",
        "body": "body 2",
        "tagList": [other_tag],
    }
    slug_other = _create_article(token, article2)

    # ----- Act ---------------------------------------------------------------
    resp = requests.get(
        f"{BASE_URL}/articles",
        params={"tag": target_tag},
    )
    assert resp.status_code == 200, f"Fetching articles failed: {resp.text}"
    payload = resp.json()

    # ----- Assert -------------------------------------------------------------
    # Verify response structure
    assert "
