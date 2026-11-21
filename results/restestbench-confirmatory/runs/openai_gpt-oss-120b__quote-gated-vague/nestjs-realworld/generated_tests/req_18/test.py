import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_user():
    """Generate a unique user payload."""
    uid = uuid.uuid4().hex[:8]
    return {
        "user": {
            "username": f"user_{uid}",
            "email": f"user_{uid}@example.com",
            "password": "Password123!",
        }
    }


def _login(user_payload):
    """Log in and return the JWT token."""
    resp = requests.post(f"{BASE_URL}/users/login", json=user_payload)
    assert resp.status_code == 200, "login should succeed"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "login response must contain token"
    return data["user"]["token"]


def _create_article(token, article_payload):
    """Create an article and return its slug."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201, "article creation should succeed"
    data = resp.json()
    assert "article" in data and "slug" in data["article"], "creation response must contain slug"
    return data["article"]["slug"]


def _get_article(slug):
    """Retrieve an article by slug."""
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, "article retrieval should succeed"
    data = resp.json()
    assert "article" in data, "retrieval response must contain article"
    return data["article"]


def test_article_taglist_is_stored_and_persisted_as_simple_array():
    # 1. Register a new user
    user_payload = _random_user()
    reg_resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert reg_resp.status_code == 201, "user registration should succeed"

    # 2. Log in to obtain a token
    token = _login(user_payload)

    # 3. Create an article with a specific tagList
    tag_list = ["pytest", "api", "conduit"]
    article_payload = {
        "article": {
            "title": "TagList Persistence Test",
            "description": "Testing tagList storage",
            "body": "Body of the article",
            "tagList": tag_list,
        }
    }
    slug = _create_article(token, article_payload)

    # 4. Retrieve the article and inspect its tagList
    article = _get_article(slug)
    returned_tag_list = article.get("tagList")

    # Assertion: the tagList should be stored correctly
    assert returned_tag_list == tag_list, "The article tagList should be stored correctly."

    # Assertion: the tagList should be persisted as a simple-array (list of strings)
    assert isinstance(returned_tag_list, list), "tagList should be a list (simple-array)."
    assert all(isinstance(t, str) for t in returned_tag_list), "All items in tagList should be strings."
