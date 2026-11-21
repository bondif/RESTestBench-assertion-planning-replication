```python
import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _random_str():
    return uuid.uuid4().hex[:8]


def test_create_comment_and_verify_retrieval():
    # ---------- 1. Register a new user ----------
    user_payload = {
        "user": {
            "username": f"testuser_{_random_str()}",
            "email": f"{_random_str()}@example.com",
            "password": "Password123!",
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert reg_resp.status_code == 201, f"User registration failed: {reg_resp.text}"
    reg_json = reg_resp.json()
    assert "user" in reg_json, "Missing 'user' key in registration response"
    token = reg_json["user"].get("token")
    assert isinstance(token, str) and token, "Token not returned after registration"

    auth_headers = {"Authorization": f"Token {token}"}

    # ---------- 2. Create an article ----------
    article_payload = {
        "article": {
            "title": f"Test Article {_random_str()}",
            "description": "Integration test article",
            "body": "This is the body of the test article.",
            "tagList": [],
        }
    }
    art_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert art_resp.status_code == 201, f"Article creation failed: {art_resp.text}"
    art_json = art_resp.json()
    # CreateArticle returns an unwrapped article object
    for field in ("slug", "title", "description", "body"):
        assert field in art_json, f"Missing '{field}' in article creation response"
    slug = art_json["slug"]
    assert isinstance(slug, str) and slug, "Article slug is invalid"

    # ---------- 3. Post a comment ----------
    comment_body = f"Test comment {_random_str()}"
    comment_payload = {"comment": {"body": comment_body}}
    com_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=auth_headers
    )
    assert com_resp.status_code in (200, 201), f"Comment creation failed: {com_resp.text}"
    com_json = com_resp.json()
    assert "article" in com_json, "Missing 'article' key in comment creation response"
    article_section = com_json["article"]
    assert isinstance(article_section, dict), "'article' should be an object"
    assert "comments" in article_section, "Missing 'comments' in article section"
    comments = article_section["comments"]
    assert isinstance(comments, list) and comments, "Comments array is empty after creation"

    # Find the newly created comment in the response
    created_comment = None
    for c in comments:
        if c.get("body") == comment_body:
            created_comment = c
            break
    assert created_comment is not None, "Created comment not found in response"
    comment_id = created_comment.get("id")
    assert isinstance(comment_id, int), "Created comment does not have a valid integer id"

    # ---------- 4. Retrieve comments for the article ----------
    get_com_resp = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    assert get_com_resp.status_code == 200, f"Fetching comments failed: {get_com_resp.text}"
    get_com_json = get_com_resp.json()
    assert "comments" in get_com_json, "Missing 'comments' key in get‑comments response"
    fetched_comments = get_com_json["comments"]
    assert isinstance(fetched_comments, list), "'comments' should be a list"

    # Verify the previously created comment is present
