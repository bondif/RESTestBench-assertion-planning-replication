import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _random_str() -> str:
    return uuid.uuid4().hex


def test_article_taglist_is_stored_and_persisted():
    # ---------- 1. Register a new user ----------
    username = f"user_{_random_str()}"
    email = f"{username}@example.com"
    password = "Password123!"

    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password,
            }
        },
    )
    assert register_resp.status_code == 201, f"Register failed: {register_resp.text}"
    reg_json = register_resp.json()
    assert "user" in reg_json, "Missing 'user' key in registration response"
    assert reg_json["user"]["email"] == email
    assert reg_json["user"]["username"] == username

    # ---------- 2. Login to obtain JWT token ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert "user" in login_json, "Missing 'user' key in login response"
    token = login_json["user"].get("token")
    assert isinstance(token, str) and token, "Token not present in login response"

    auth_headers = {"Authorization": f"Token {token}"}

    # ---------- 3. Create an article with a tag list ----------
    title = f"Test Article {_random_str()}"
    description = "Test description"
    body = "Test body content"
    tag_list = ["pytest", "api", "conduit"]

    create_resp = requests.post(
        f"{BASE_URL}/articles",
        json={
            "article": {
                "title": title,
                "description": description,
                "body": body,
                "tagList": tag_list,
            }
        },
        headers=auth_headers,
    )
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.text}"
    article_json = create_resp.json()
    # UnwrappedArticleResponse returns fields directly (no wrapper)
    for field in ("slug", "title", "description", "body", "tagList"):
        assert field in article_json, f"Missing '{field}' in create article response"

    assert article_json["title"] == title
    assert article_json["description"] == description
    assert article_json["body"] == body
    assert isinstance(article_json["tagList"], list), "tagList is not a list"
    assert article_json["tagList"] == tag_list, "tagList does not match input"

    slug = article_json["slug"]
    assert isinstance(slug, str) and slug, "Slug is missing or not a string"

    # ---------- 4. Retrieve the article and verify persisted tag list ----------
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}", headers=auth_headers)
    assert get_resp.status_code == 200, f"Fetching article failed: {get_resp.text}"
    get_json = get_resp.json()
    assert "article" in get_json, "Missing 'article' wrapper in get response"
    fetched = get_json["article"]

    for field in ("slug", "title", "description", "body", "tagList"):
        assert field in fetched, f"Missing '{field}' in fetched article"

    assert fetched["slug"] == slug
    assert fetched["title"] == title
    assert fetched["description"] == description
    assert fetched["body"] == body
    assert isinstance(fetched["tagList"], list), "Fetched tagList is not a list"
    assert fetched["tagList"] == tag_list, "Persisted tagList does not match original"

    # Ensure each tag is a string (simple-array requirement)
    for tag in fetched["tagList"]:
        assert isinstance(tag, str), f"Tag '{tag}' is not a string"
