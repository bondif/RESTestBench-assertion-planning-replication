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
    assert "user" in data, "Response missing 'user' key"
    return data["user"]


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Login response malformed"
    return data["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str) -> dict:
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
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly (no wrapper)
    for field in ("slug", "title", "description", "body"):
        assert field in data, f"Created article missing '{field}'"
    return data


def _get_article(slug: str) -> dict:
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Fetching article failed: {resp.text}"
    data = resp.json()
    assert "article" in data, "Get article response missing 'article' key"
    return data["article"]


def test_article_title_and_description_storage_and_retrieval():
    # ----- Arrange -----
    unique_id = uuid.uuid4().hex
    username = f"user_{unique_id}"
    email = f"{unique_id}@example.com"
    password = "Password123!"

    # Register and login
    _register_user(username, email, password)
    token = _login_user(email, password)

    # Article data
    article_title = f"Test Title {unique_id}"
    article_description = f"Test Description {unique_id}"
    article_body = "This is the body of the test article."

    # ----- Act -----
    created = _create_article(token, article_title, article_description, article_body)
    slug = created["slug"]
    assert isinstance(slug, str) and slug, "Slug should be a non‑empty string"

    fetched = _get_article(slug)

    # ----- Assert -----
    # Verify title and description are exactly as sent
    assert fetched["title"] == article_title, "Title mismatch after retrieval"
    assert fetched["description"] == article_description, "Description mismatch after retrieval"

    # Verify other fields have correct types
    assert isinstance(fetched["title"], str)
    assert isinstance(fetched["description"], str)
    assert isinstance(fetched["body"], str)
    assert isinstance(fetched["slug"], str)
    assert isinstance(fetched["created"], str)
    assert isinstance(fetched["updated"], str)
    assert isinstance(fetched["favoriteCount"], int)
    assert isinstance(fetched["author"], dict)
    assert "username" in fetched["author"]
