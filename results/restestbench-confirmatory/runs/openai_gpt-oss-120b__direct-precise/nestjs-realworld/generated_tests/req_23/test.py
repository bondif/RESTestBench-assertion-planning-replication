```python
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Register failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Missing user key in registration response"
    assert "token" in data["user"], "Missing token in registration response"
    return data["user"]


def follow_user(follower_token: str, username_to_follow: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/profiles/{username_to_follow}/follow",
        headers={"Authorization": f"Token {follower_token}"},
    )
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data, "Missing profile key in follow response"
    assert data["profile"]["following"] is True, "Follow flag not set"


def create_article(author_token: str, title: str, description: str, body: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers={"Authorization": f"Token {author_token}"},
    )
    assert resp.status_code == 201, f"Create article failed: {resp.text}"
    data = resp.json()
    assert "article" in data, "Missing article key in create response"
    return data["article"]


def get_feed(user_token: str, limit: int, offset: int = 0) -> dict:
    params = {"limit": limit, "offset": offset}
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        params=params,
        headers={"Authorization": f"Token {user_token}"},
    )
    assert resp.status_code == 200, f"Get feed failed: {resp.text}"
    data = resp.json()
    assert "articles" in data and "articlesCount" in data, "Invalid feed response structure"
    return data


def test_feed_pagination():
    # 1. Register users
    user1 = register_user(
        username="feedpageuser1",
        email="feedpageuser1@test.com",
        password="pass123",
    )
    user2 = register_user(
        username="feedpageauthor1",
        email="feedpageauthor1@test.com",
        password="pass123",
