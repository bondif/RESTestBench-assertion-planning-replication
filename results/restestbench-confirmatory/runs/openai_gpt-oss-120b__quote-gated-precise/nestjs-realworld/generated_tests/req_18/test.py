import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> str:
    """Register a new user and return the JWT token."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # structural precondition: registration must succeed
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    data = resp.json()
    # token is returned inside the wrapped user object
    return data["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str, tag_list):
    """Create an article and return its slug."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": tag_list,
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    # structural precondition: article creation must succeed
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    return resp.json()["slug"]


def _get_article(slug: str):
    """Retrieve an article by slug."""
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    # structural precondition: article retrieval must succeed
    assert resp.status_code == 200, f"Get article failed: {resp.text}"
    return resp.json()["article"]


def test_taglist_handling():
    # ----- setup: create a unique user -----
    unique_id = uuid.uuid4().hex[:8]
    username = f"taglistuser1_{unique_id}"
    email = f"taglistuser1_{unique_id}@test.com"
    password = "pass123"
    token = _register_user(username, email, password)

    # ----- scenario 1: article with non‑empty tag list -----
    slug1 = _create_article(
        token=token,
        title="Multi Tag Article",
        description="An article with multiple tags",
        body="Content of the article.",
        tag_list=["tag1", "tag2", "tag3"],
    )
    article1 = _get_article(slug1)
    # planned assertion
    assert article1["tagList"] == ["tag1", "tag2", "tag3"]

    # ----- scenario 2: article with empty tag list -----
    slug2 = _create_article(
        token=token,
        title="Empty Tag Article",
        description="An article with no tags",
        body="Content of the second article.",
        tag_list=[],
    )
    article2 = _get_article(slug2)
    # planned assertion
    assert article2["tagList"] == []
