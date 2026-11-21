import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _auth_header(token: str) -> dict:
    return {"Authorization": f"Token {token}"}


@pytest.fixture(scope="function")
def user_token():
    """Create a fresh user and return its authentication token."""
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "Password123!"

    # Register the user
    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert register_resp.status_code == 201, "User registration failed"

    # The registration response already contains a token
    token = register_resp.json()["user"]["token"]
    return {"username": username, "token": token}


def test_article_deletion_removes_article(user_token):
    """
    Verify that deleting an article:
    1. Returns a 200 status code.
    2. Makes the article no longer retrievable via GET /articles/{slug}.
    3. Removes the article's slug from the list returned by GET /articles?author={username}.
    """
    username = user_token["username"]
    token = user_token["token"]
    headers = _auth_header(token)

    # -------------------------------------------------
    # Create a new article
    # -------------------------------------------------
    article_payload = {
        "article": {
            "title": f"Test Title {uuid.uuid4().hex[:6]}",
            "description": "Test description",
            "body": "Test body content",
            "tagList": [],
        }
    }
    create_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=headers
    )
    assert create_resp.status_code == 201, "Article creation failed"
    slug = create_resp.json()["slug"]

    # -------------------------------------------------
    # Delete the article
    # -------------------------------------------------
    delete_resp = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    # Assertion 1: Deleting returns a 200 status code (EmptyOkResponse)
    assert delete_resp.status_code == 200, "Article deletion did not return 200"

    # -------------------------------------------------
    # Verify the article is no longer retrievable
    # -------------------------------------------------
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    # Assertion 2: GET after delete does NOT return 200
    assert get_resp.status_code != 200, "Deleted article is still retrievable"

    # -------------------------------------------------
    # Verify the slug is absent from the author's article list
    # -------------------------------------------------
    list_resp = requests.get(f"{BASE_URL}/articles", params={"author": username}, headers=headers)
    assert list_resp.status_code == 200, "Failed to fetch articles list"
    articles = list_resp.json().get("articles", [])
    slugs = [article.get("slug") for article in articles]
    # Assertion 3: Deleted slug is not present in the list
    assert slug not in slugs, "Deleted article slug still present in articles list"
