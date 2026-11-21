import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="function")
def auth_token():
    """Register a new user and return the authentication token."""
    username = f"commentuser_{uuid.uuid4().hex[:8]}"
    email = f"{username}@test.com"
    password = "pass123"

    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }

    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # Structural pre‑condition: the response must contain a token we can use.
    token = resp.json().get("user", {}).get("token")
    assert token, "Registration response did not contain a token"
    return token


def test_comment_flow(auth_token):
    """Exercise creating an article, adding a comment, and retrieving comments."""
    headers = {"Authorization": f"Token {auth_token}"}

    # 1. Create an article
    article_payload = {
        "article": {
            "title": "Comment Test Article",
            "description": "Test description",
            "body": "Test body",
        }
    }
    create_article_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=headers
    )
    # Structural pre‑condition: obtain the article slug for later calls.
    article_json = create_article_resp.json()
    slug = (
        article_json.get("slug")
        or article_json.get("article", {}).get("slug")
        or article_json.get("article", {}).get("slug")
    )
    assert slug, "Article creation response did not contain a slug"

    # 2. Post a comment on the article
    comment_payload = {"comment": {"body": "This is my test comment"}}
    requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        json=comment_payload,
        headers=headers,
    )

    # 3. Retrieve comments for the article
    requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=headers)
