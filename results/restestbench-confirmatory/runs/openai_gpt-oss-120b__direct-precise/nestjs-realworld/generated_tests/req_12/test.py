import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"User registration failed: {resp.text}"


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Token missing in login response"
    return data["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str, tag_list: list) -> dict:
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
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields at top level
    for field in ("slug", "title", "tagList"):
        assert field in data, f"Missing '{field}' in article creation response"
    return data


def _get_articles_by_tag(tag: str) -> dict:
    resp = requests.get(f"{BASE_URL}/articles", params={"tag": tag})
    assert resp.status_code == 200, f"GET /articles?tag={tag} failed: {resp.text}"
    data = resp.json()
    assert "articlesCount" in data and isinstance(data["articlesCount"], int)
    assert "articles" in data and isinstance(data["articles"], list)
    return data


def test_article_tag_filtering():
    # ---------- Arrange ----------
    # Unique user credentials
    uniq = uuid.uuid4().hex[:8]
    username = f"user_{uniq}"
    email = f"{username}@example.com"
    password = "Password123!"

    # Register and obtain auth token
    _register_user(username, email, password)
    token = _login_user(email, password)

    # Create three articles
    article1 = _create_article(
        token,
        title="First Tagged Article",
        description="desc 1",
        body="body 1",
        tag_list=["javascript", "testing"],
    )
    article2 = _create_article(
        token,
        title="Second Tagged Article",
        description="desc 2",
        body="body 2",
        tag_list=["python", "testing"],
    )
    article3 = _create_article(
        token,
        title="No Match Article",
        description="desc 3",
        body="body 3",
        tag_list=["ruby"],
    )

    # ---------- Act & Assert ----------
    # 1. Filter by tag=javascript
    data_js = _get_articles_by_tag("javascript")
    assert data_js["articlesCount"] == 1, "Expected exactly one article for tag 'javascript'"
    titles_js = {a["title"] for a in data_js["articles"]}
    assert titles_js == {"First Tagged Article"}, f"Unexpected titles for tag 'javascript': {titles_js}"

    # 2. Filter by tag=testing
    data_testing = _get_articles_by_tag("testing")
    assert data_testing["articlesCount"] == 2, "Expected two articles for tag 'testing'"
    titles_testing = {a["title"] for a in data_testing["articles"]}
    expected_testing = {"First Tagged Article", "Second Tagged Article"}
    assert titles_testing == expected_testing, f"Unexpected titles for tag 'testing': {titles_testing}"

    # 3. Filter by a non‑existent tag
    data_none = _get_articles_by_tag("nonexistent")
    assert data_none["articlesCount"] == 0, "Expected zero articles for a non‑existent tag"
    assert data_none["articles"] == [], "Articles list should be empty for a non‑existent tag"
