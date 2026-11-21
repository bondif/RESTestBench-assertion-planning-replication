```python
import uuid
import time
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def _register_user():
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "Password123!"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code in (200, 201), f"User registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Missing 'user' key in registration response"
    assert "token" in data["user"], "Missing token after registration"
    return {
        "username": username,
        "email": email,
        "password": password,
        "token": data["user"]["token"],
    }


def _login_user(email, password):
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Missing 'user' key in login response"
    assert "token" in data["user"], "Missing token after login"
    return data["user"]["token"]


def _create_article(token, title, description, body, tag_list=None):
    headers = {"Authorization": f"Token {token}"}
    article = {"title": title, "description": description, "body": body}
    if tag_list is not None:
        article["tagList"] = tag_list
    payload = {"article": article}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields at top level
    for field in ("slug", "title", "description", "body"):
        assert field in data, f"Missing '{field}' in create response"
    return data


def _update_article(token, slug, title=None, description=None, body=None):
    headers = {"Authorization": f"Token {token}"}
    article = {}
    if title is not None:
        article["title"] = title
    if description is not None:
        article["description"] = description
    if body is not None:
        article["body"] = body
    payload = {"article": article}
    resp = requests.put(f"{BASE_URL}/articles/{slug}", json=payload, headers=headers)
    assert resp.status_code == 200, f"Article update failed: {resp.text}"
    data = resp.json()
    assert "article" in data, "Missing 'article' key in update response"
    return data["article"]


def _get_article(slug):
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Get article failed: {resp.text}"
    data = resp.json()
    assert "article" in data, "Missing 'article' key in get response"
    return data["article"]


def test_update_article_preserves_slug_and_updates_fields():
    # ----- Arrange -----
    user = _register_user()
    token = _login_user(user["email"], user["password"])

    original_title = "Original Title"
    original_description = "Original description"
    original_body = "Original body content"
    tags = ["test", "api"]

    created = _create_article(
        token,
        title=original_title,
        description=original_description,
        body=original_body,
        tag_list=tags,
    )
    slug = created["slug"]
    assert isinstance(slug, str) and slug, "Slug should be a non‑empty string"

    # ----- Act -----
    new_title = "Updated Title"
    new_description = "Updated description"
    new_body = "Updated body content"

    # Ensure a measurable time gap for updated timestamp (
