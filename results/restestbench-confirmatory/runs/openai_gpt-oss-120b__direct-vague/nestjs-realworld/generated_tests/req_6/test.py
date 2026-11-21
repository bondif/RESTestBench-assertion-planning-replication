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
    data = resp.json()
    assert "user" in data and "token" in data["user"]
    return data["user"]


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"]
    return data["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    data = resp.json()
    assert "article" in data and "slug" in data["article"]
    return data["article"]


def _follow_user(token: str, username: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data and data["profile"]["username"] == username
    return data["profile"]


def _get_feed(token: str) -> dict:
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, f"Feed request failed: {resp.text}"
    data = resp.json()
    assert "articles" in data and isinstance(data["articles"], list)
    assert "articlesCount" in data and isinstance(data["articlesCount"], int)
    return data


def test_feed_returns_only_followed_user_articles():
    # ----- Arrange: create three distinct users -----
    pwd = "Password123!"
    user_a = {
        "username": f"user_a_{uuid.uuid4().hex[:8]}",
        "email": f"user_a_{uuid.uuid4().hex[:8]}@example.com",
        "password": pwd,
    }
    user_b = {
        "username": f"user_b_{uuid.uuid4().hex[:8]}",
        "email": f"user_b_{uuid.uuid4().hex[:8]}@example.com",
        "password": pwd,
    }
    user_c = {
        "username": f"user_c_{uuid.uuid4().hex[:8]}",
        "email": f"user_c_{uuid.uuid4().hex[:8]}@example.com",
        "password": pwd,
    }

    _register_user(**user_a)
    _register_user(**user_b)
    _register_user(**user_c)

    token_a = _login_user(user_a["email"], user_a["password"])
    token_b = _login_user(user_b["email"], user_b["password"])
    token_c = _login_user(user_c["email"], user_c["password"])

    # ----- Act: create one article for each of user B and C -----
    article_b = _create_article(
        token_b,
        title=f"Article by B {uuid
