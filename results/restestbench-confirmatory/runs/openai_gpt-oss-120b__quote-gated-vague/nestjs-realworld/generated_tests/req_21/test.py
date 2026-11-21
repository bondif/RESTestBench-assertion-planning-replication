import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return its credentials."""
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
    assert resp.status_code == 201  # registration succeeded
    return {"email": email, "password": password}


def _login_user(creds):
    """Log in with the given credentials and return the JWT token."""
    payload = {"user": {"email": creds["email"], "password": creds["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201)  # login succeeded
    data = resp.json()
    return data["user"]["token"]


def _create_article(token, title, description, body):
    """Create an article and return the slug."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201  # article created
    data = resp.json()
    return data["slug"]


def _get_article(slug):
    """Retrieve an article by slug."""
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200  # article fetched
    return resp.json()["article"]


def test_article_title_and_description_are_correctly_stored_and_retrieved():
    # Arrange: register & log in
    creds = _register_user()
    token = _login_user(creds)

    # Define article data
    title = "Test Title " + uuid.uuid4().hex[:6]
    description = "Test Description " + uuid.uuid4().hex[:6]
    body = "Test body content."

    # Act: create article then retrieve it
    slug = _create_article(token, title, description, body)
    article = _get_article(slug)

    # Assert: title and description match what was sent
    assert article["title"] == title
    assert article["description"] == description
