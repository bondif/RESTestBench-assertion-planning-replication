```python
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Register failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Missing 'user' key in registration response"
    assert data["user"]["username"] == username, "Registered username mismatch"


def login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Missing 'user' key in login response"
    token = data["user"].get("token")
    assert isinstance(token, str) and token, "Token not present in login response"
    return token


def create_article(token: str, title: str, description: str = "desc", body: str = "body") -> str:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers=headers,
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly, not under a wrapper
    for field in ("slug", "title", "description", "body"):
        assert field in data, f"Missing '{field}' in article creation response"
    assert data["title"] == title, "Created article title mismatch"
    return data["slug"]


def get_articles(params: dict = None, token: str = None) -> dict:
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    resp = requests.get(f"{BASE_URL}/articles", params=params, headers=headers)
    assert resp.status_code == 200, f"GET /articles failed: {resp.text}"
    data = resp.json()
    assert "articles" in data and isinstance(data["articles"], list), "Missing or invalid 'articles'"
    assert "articlesCount" in data and isinstance(data["articlesCount"], int), "Missing or invalid 'articlesCount'"
    return data


def test_article_filter_by_author():
    # ----- Setup users -----
    user1 = {"username": "author1", "email": "author1@test.com", "password": "pass123"}
    user2 = {"username": "author2", "email": "author2@test.com", "password": "pass123"}

    register_user(**user1)
    register_user(**user2)

    token1 = login_user(user1["email"], user1["password"])
    token2 = login_user(user2["email"], user2["password"])

    # ----- Create articles -----
    title1 = "Article By
