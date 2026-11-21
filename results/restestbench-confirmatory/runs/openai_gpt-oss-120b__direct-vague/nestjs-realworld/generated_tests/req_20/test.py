import uuid

import pytest
import requests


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
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    return {"email": email, "password": password}


def _login_user(creds):
    payload = {"user": {"email": creds["email"], "password": creds["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Token missing in login response"
    return data["user"]["token"]


def _create_article(token, title):
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": "Test description",
            "body": "Test body content",
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    data = resp.json()
    assert "slug" in data, "Response missing 'slug'"
    assert isinstance(data["slug"], str), "'slug' is not a string"
    return data["slug"]


def test_article_slug_uniqueness_random_suffix():
    # 1. Register and login a test user
    creds = _register_user()
    token = _login_user(creds)

    # 2. Create first article with a given title
    title = "Unique Slug Test"
    slug1 = _create_article(token, title)

    # 3. Create second article with the same title
    slug2 = _create_article(token, title)

    # 4. Verify slugs are unique and follow expected pattern
    base_slug = "unique-slug-test"

    # first slug should be the base slug (or start with it)
    assert slug1 == base_slug or slug1.startswith(f"{base_slug}-"), (
        f"First slug '{slug1}' does not match expected pattern"
    )

    # second slug must be different from the first
    assert slug2 != slug1, "Second slug is not unique"

    # second slug must start with base slug plus a hyphen suffix
    assert slug2.startswith(f"{base_slug}-"), (
        f"Second slug '{slug2}' does not contain expected random suffix"
    )
