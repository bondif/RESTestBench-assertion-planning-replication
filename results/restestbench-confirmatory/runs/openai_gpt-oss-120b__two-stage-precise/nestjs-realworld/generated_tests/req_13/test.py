import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> str:
    """Register a new user and return the authentication token."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    data = resp.json()
    # The response schema wraps the user object under the "user" key
    return data["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> None:
    """Create an article using the provided auth token."""
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"


def get_articles(params: dict = None) -> dict:
    """GET /articles with optional query parameters."""
    resp = requests.get(f"{BASE_URL}/articles", params=params)
    assert resp.status_code == 200, f"Fetching articles failed: {resp.text}"
    return resp.json()


def test_article_filters():
    # Register two users
    token1 = register_user(
        username="author1",
        email="author1@test.com",
        password="pass123",
    )
    token2 = register_user(
        username="author2",
        email="author2@test.com",
        password="pass123",
    )

    # Each user creates one article
    create_article(
        token=token1,
        title="Article By Author1",
        description="Desc 1",
        body="Body 1",
    )
    create_article(
        token=token2,
        title="Article By Author2",
        description="Desc 2",
        body="Body 2",
    )

    # GET articles filtered by author1
    resp1 = get_articles(params={"author": "author1"})
    assert "articles" in resp1
    assert "articlesCount" in resp1

    # GET articles filtered by author2
    resp2 = get_articles(params={"author": "author2"})
    assert "articles" in resp2
    assert "articlesCount" in resp2

    # GET all articles (no filter)
    resp_all = get_articles()
    assert "articles" in resp_all
    assert "articlesCount" in resp_all
