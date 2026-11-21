```python
import uuid
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data and isinstance(data["user"], dict)
    return data["user"]


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and isinstance(data["user"], dict)
    token = data["user"].get("token")
    assert isinstance(token, str) and token, "Token missing in login response"
    return token


def _create_article(token: str, title: str, description: str, body: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    article = resp.json()
    required_keys = {"slug", "title", "description", "body", "tagList", "created", "updated", "favoriteCount"}
    assert required_keys.issubset(article.keys()), f"Missing keys in article response: {article}"
    return article


def _follow_user(token: str, username: str):
    resp = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    data = resp.json()
    assert "profile" in data and isinstance(data["profile"], dict)


def _get_feed(token: str, limit: int = None, offset: int = None) -> dict:
    params = {}
    if limit is not None:
        params["limit"] = limit
    if offset is not None:
        params["offset"] = offset
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        params=params,
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, f"Feed request failed: {resp.text}"
    data = resp.json()
    assert "articles" in data and isinstance(data
