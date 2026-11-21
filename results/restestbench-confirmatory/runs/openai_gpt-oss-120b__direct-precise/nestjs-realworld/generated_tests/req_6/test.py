```python
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"Register {username} failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Missing 'user' key in registration response"
    user = data["user"]
    for field in ("email", "username", "token", "bio", "image"):
        assert field in user, f"Missing '{field}' in registration response"
    return user["token"]


def create_article(token: str, title: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={
            "article": {
                "title": title,
                "description": f"{title} description",
                "body": f"{title} body",
                "tagList": [],
            }
        },
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 201, f"Create article '{title}' failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly (no 'article' wrapper)
    for field in ("slug", "title", "description", "body", "created", "updated"):
        assert field in data, f"Missing '{field}' in article creation response"
    assert data["title"] == title
    return data["slug"]


def follow_user(token: str, username: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code in (200, 201), f"Follow {username} failed: {resp
