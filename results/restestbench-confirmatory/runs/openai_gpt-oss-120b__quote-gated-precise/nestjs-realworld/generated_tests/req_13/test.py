import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"Unexpected status {resp.status_code} on register"
    return resp.json()


def login_user(email: str, password: str) -> str:
    """Log in a user and return the JWT token string."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201), f"Unexpected status {resp.status_code} on login"
    data = resp.json()
    assert "user" in data and "token" in data["user"]
    return data["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> dict:
    """Create an article and return the JSON response."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": [],
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, f"Unexpected status {resp.status_code} on article creation"
    return resp.json()


def get_articles(token: str = None, params: dict = None) -> dict:
    """Retrieve articles with optional auth token and query parameters."""
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    resp = requests.get(f"{BASE_URL}/articles", headers=headers, params=params or {})
    assert resp.status_code == 200, f"Unexpected status {resp.status_code} on get articles"
    return resp.json()


def extract_slug_from_create_response(resp: dict) -> str:
    """Helper to get the article slug from the create‑article response."""
    # The unwrapped response contains a top‑level "slug" field.
    assert "slug" in resp
    return resp["slug"]


def test_article_filters():
    # ------------------------------------------------------------------
    # 1. Register two users
    # ------------------------------------------------------------------
    user1 = register_user("author1", "author1@test.com", "pass123")
    user2 = register_user("author2", "author2@test.com", "pass123")

    # ------------------------------------------------------------------
    # 2. Log them in to obtain JWT tokens
    # ------------------------------------------------------------------
    token1 = login_user("author1@test.com", "pass123")
    token2 = login_user("author2@test.com", "pass123")

    # ------------------------------------------------------------------
    # 3. Each user creates one article
    # ------------------------------------------------------------------
    art1_resp = create_article(
        token1,
        title="Article By Author1",
        description="desc 1",
        body="body 1",
    )
    art2_resp = create_article(
        token2,
        title="Article By Author2",
        description="desc 2",
        body="body 2",
    )

    # Store slugs for potential later cleanup (not asserted here)
    slug1 = extract_slug_from_create_response(art1_resp)
    slug2 = extract_slug_from_create_response(art2_resp)

    # ------------------------------------------------------------------
    # 4. GET /api/articles?author=author1
    # ------------------------------------------------------------------
    resp_a1 = get_articles(params={"author": "author1"})
    # Structural checks only
    assert isinstance(resp_a1, dict)
    assert "articlesCount" in resp_a1
    assert "articles" in resp_a1
    assert isinstance(resp_a1["articles"], list)

    # ------------------------------------------------------------------
    # 5. GET /api/articles?author=author2
    # ------------------------------------------------------------------
    resp_a2 = get_articles(params={"author": "author2"})
    assert isinstance(resp_a2, dict)
    assert "articlesCount" in resp_a2
    assert "articles" in resp_a2
    assert isinstance(resp_a2["articles"], list)

    # ------------------------------------------------------------------
    # 6. GET /api/articles (no filter)
    # ------------------------------------------------------------------
    resp_all = get_articles()
    assert isinstance(resp_all, dict)
    assert "articlesCount" in resp_all
    assert "articles" in resp_all
    assert isinstance(resp_all["articles"], list)

    # Note: No assertions are made about the exact values of
    # `articlesCount` or the contents of the `articles` array,
    # because the planned_assertions list is empty.
