```python
import uuid
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def _random_str() -> str:
    return uuid.uuid4().hex[:12]


def test_comment_deletion_removes_comment_from_article_comments_list():
    # ---------- 1. Register a new user ----------
    username = f"user_{_random_str()}"
    email = f"{_random_str()}@example.com"
    password = "Password123!"

    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password,
            }
        },
    )
    assert register_resp.status_code == 201, f"User registration failed: {register_resp.text}"
    register_json = register_resp.json()
    assert "user" in register_json, "Missing 'user' key in registration response"
    assert isinstance(register_json["user"], dict), "'user' should be an object"
    token = register_json["user"].get("token")
    assert isinstance(token, str) and token, "Token not returned after registration"

    # ---------- 2. Create an article ----------
    article_payload = {
        "article": {
            "title": "Test Article",
            "description": "Test description",
            "body": "Test body content",
            "tagList": [],
        }
    }
    article_resp = requests.post(
        f"{BASE_URL}/articles",
        json=article_payload,
        headers={"Authorization": f"Token {token}"},
    )
    assert article_resp.status_code == 201, f"Article creation failed: {article_resp.text}"
    article_json = article_resp.json()
    for field in ("slug", "title", "description", "body", "tagList", "created", "updated", "favoriteCount"):
        assert field in article_json, f"Missing '{field}' in article response"
    slug = article_json["slug"]
    assert isinstance(slug, str) and slug, "Article slug is invalid"

    # ---------- 3. Add a comment ----------
    comment_body = "This is a test comment"
    comment_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        json={"comment": {"body": comment_body}},
        headers={"Authorization": f"Token {token}"},
    )
    assert comment_resp.status_code in (200, 201), f"Comment creation failed: {comment_resp.text}"
    comment_json = comment_resp.json()
    assert "article" in comment_json, "Missing 'article' in comment creation response"
    comments = comment_json["article"].get("comments", [])
    assert isinstance(comments, list) and comments, "Comments array missing or empty after creation"
    created_comment = next((c for c in comments if c.get("body") == comment_body), None)
    assert created_comment is not None, "Created comment not found in response"
    comment_id = created_comment.get("id")
    assert isinstance(comment_id, int), "Comment ID is not an integer"

    # ---------- 4. Verify comment appears in list ----------
    list_resp = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    assert list_resp.status_code == 200, f"Fetching comments failed: {list_resp.text}"
    list_json = list_resp.json()
    assert "comments" in
