import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the credentials used."""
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
    assert resp.status_code == 201, "User registration should succeed"
    return {"email": email, "password": password}


def _login_user(creds):
    """Log in with the given credentials and return the JWT token."""
    payload = {"user": {"email": creds["email"], "password": creds["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201), "Login should succeed"
    data = resp.json()
    # The token is wrapped in a "user" object per the spec
    token = data["user"]["token"]
    return token


def _create_article(token, tag_list):
    """Create an article with the supplied tag list and return the article slug."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": f"Test Article {uuid.uuid4().hex[:6]}",
            "description": "Testing tagList persistence",
            "body": "Lorem ipsum dolor sit amet.",
            "tagList": tag_list,
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, "Article creation should succeed"
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly, including "slug"
    slug = data["slug"]
    return slug


def _get_article(token, slug):
    """Retrieve an article by slug."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert resp.status_code == 200, "Fetching the article should succeed"
    return resp.json()


def test_article_taglist_is_stored_and_persisted():
    """
    Verify that an article's tagList can be sent to the API and later retrieved
    without asserting on its exact contents (no outcome oracle beyond structural checks).
    """
    # 1. Register and log in a fresh user
    creds = _register_user()
    token = _login_user(creds)

    # 2. Create an article with a simple array of tags
    tags_to_send = ["pytest", "api", "conduit"]
    slug = _create_article(token, tags_to_send)

    # 3. Retrieve the article and perform only structural assertions
    article_data = _get_article(token, slug)

    # Ensure the response shape matches the expected wrapper
    assert "article" in article_data, "Response should contain 'article' wrapper"
    article = article_data["article"]
    # Verify that the tagList field exists and is an array (list in Python)
    assert "tagList" in article, "Article should contain a 'tagList' field"
    assert isinstance(article["tagList"], list), "'tagList' should be a list"
    # No further assertions about the contents of tagList as per the empty planned_assertions list
