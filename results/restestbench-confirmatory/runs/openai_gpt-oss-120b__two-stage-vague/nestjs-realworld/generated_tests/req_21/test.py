```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the credentials."""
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
    assert "user" in data and "token" in data["user"], "Login response must contain a token"
    return data["user"]["token"]


def _create_article(token, title, description, body="Test body"):
    """Create an article and return the response JSON."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code in (200, 201), "Article creation should succeed"
    return resp.json()


def _get_article(slug):
    """Retrieve an article by slug."""
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, "Fetching the article should succeed"
    return resp.json()


def test_article_title_and_description_are_stored_and_retrieved():
    # ----- Arrange: register and log in -----
    creds = _register_user()
    token = _login_user(creds)

    # ----- Act: create a new article -----
    title = f"Test Title {uuid.uuid4().hex[:6]}"
    description = f"Test Description {uuid.uuid4().hex[:6]}"
    create_resp = _create_article(token, title, description)

    # The POST /articles response is an unwrapped article object
    # Claim 1: response contains title and description that exactly match the submitted values
    assert create_resp.get("title") == title, "POST response title must match submitted title"
    assert create_resp.get("description") == description, "POST response description must match submitted description"

    # Capture the slug for later retrieval
    slug = create_resp.get("slug")
    assert slug, "POST response must include a slug"

    # ----- Act: retrieve the article by slug -----
    get_resp = _get_article(slug)

    # The GET /articles/{slug} response wraps the article under the "article" key
    article = get_resp.get("article", {})

    # Claim 2: GET response returns title and description identical to those provided during creation
    assert article.get("title") == title, "GET response title must match the title used during creation"
    assert article.get("description") == description, "GET response description must match the description used during creation"

    # Claim 3: The slug from POST can be used for GET and the
