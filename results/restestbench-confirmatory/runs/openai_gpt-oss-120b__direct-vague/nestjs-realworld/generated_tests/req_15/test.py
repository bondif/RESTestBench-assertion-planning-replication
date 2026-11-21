```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    return resp.json()["user"]


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    return resp.json()["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str, tag_list=None) -> dict:
    if tag_list is None:
        tag_list = []
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={
            "article": {
                "title": title,
                "description": description,
                "body": body,
                "tagList": tag_list,
            }
        },
        headers=headers,
    )
    assert resp.status_code in (200, 201), f"Create article failed: {resp.text}"
    # The response schema for POST /articles is UnwrappedArticleResponse
    data = resp.json()
    # It returns fields directly, not wrapped under "article"
    return {
        "slug": data["slug"],
        "title": data["title"],
        "description": data["description"],
        "body": data["body"],
    }


def _get_articles(token: str, author: str, limit: int, offset: int) -> dict:
    headers = {"Authorization": f"Token {token}"}
    params = {"author": author, "limit": limit, "offset": offset}
    resp = requests.get(f"{BASE_URL}/articles", headers=headers, params=params)
    assert resp.status_code == 200, f"Get articles failed: {resp.text}"
    return resp.json()


@pytest.mark.parametrize("total_articles", [5])
def test_article_pagination_limit_offset(total_articles):
    # ----- Arrange ---------------------------------------------------------
    # Create a unique user
    uid = uuid.uuid4().hex[:8]
    username = f"user_{uid}"
    email = f"{uid}@example.com"
    password = "Password123!"

    _register_user(username, email, password)
    token = _login_user(email, password)

    # Create a known set of articles
    created_slugs = []
    for i in range(1, total_articles + 1):
        title = f"Test Article {i}"
        description = f"Description {i}"
        body = f"Body content for article {i}"
        article = _create_article(token, title, description, body)
        created_slugs.append(article["slug"])

    # The API returns most recent articles first, so reverse the creation order
    expected_order = list(reversed(created_slugs))

    # ----- Act & Assert -----------------------------------------------------

    # Page 1: limit=2, offset=0
    page1 = _get_articles(token, author=username, limit=2, offset=0)
    assert "articles" in page1 and "articlesCount" in page1
    assert page1["articlesCount"] == total_articles
    assert len(page1["articles"]) == 2

    # Verify slugs match the two most recent articles
    assert page
