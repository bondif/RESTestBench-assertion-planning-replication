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


def _create_article(token: str, title: str, description: str, body: str, tag_list=None) -> str:
    if tag_list is None:
        tag_list = []
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body, "tagList": tag_list}},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    data = resp.json()
    # The response for POST /articles is an unwrapped article object
    for key in ("slug", "title", "description", "body"):
        assert key in data, f"Missing '{key}' in article creation response"
    return data["slug"]


def _get_articles_by_author(author_username: str) -> dict:
    resp = requests.get(f"{BASE_URL}/articles", params={"author": author_username})
    assert resp.status_code == 200, f"Fetching articles failed: {resp.text}"
    return resp.json()


def test_filter_articles_by_author():
    # ---------- Arrange ----------
    # Unique data for the test run
    pwd = "Password123!"
    user1_name = f"user_{uuid.uuid4().hex[:8]}"
    user1_email = f"{user1_name}@example.com"

    user2_name = f"user_{uuid.uuid4().hex[:8]}"
    user2_email = f"{user2_name}@example.com"

    # Register both users
    _register_user(user1_name, user1_email, pwd)
    _register_user(user2_name, user2_email, pwd)

    # Login both users
    token1 = _login_user(user1_email, pwd)
    token2 = _login_user(user2_email, pwd)

    # Create one article for each user
    article1_slug = _create_article(
        token1,
        title="Test Article By Author 1",
        description="Desc 1",
        body="Body 1",
    )
    article2_slug = _create_article(
        token2,
        title="Test Article By Author 2",
        description="Desc 2",
        body="Body 2",
    )

    # ---------- Act ----------
    result = _get_articles_by_author(user1_name)

    # ---------- Assert ----------
    # Verify response structure
    assert isinstance(result, dict), "Response is not a JSON object"
    assert "articles" in result, "'articles' key missing in response"
    assert "articlesCount" in result, "'articlesCount' key missing in response"

    articles = result["articles"]
    count = result["articlesCount"]

    assert isinstance(articles, list), "'articles' is not a list"
    assert isinstance(count, int), "'articlesCount' is not an integer"
    assert count == len(articles), "articlesCount does not match length of articles list"

    # All returned articles must be authored by user1
    for article in articles:
        assert isinstance(article, dict), "Article entry is not a dict"
        assert "author" in article, "Article missing 'author' field"
        author =
