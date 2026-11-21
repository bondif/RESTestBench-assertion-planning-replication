```python
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_delete_comment_flow():
    # ---------- 1. Register user ----------
    register_payload = {
        "user": {
            "username": "delcommentuser1",
            "email": "delcommentuser1@test.com",
            "password": "pass123"
        }
    }
    r = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert r.status_code in (200, 201), f"User registration failed: {r.status_code} {r.text}"
    data = r.json()
    assert "user" in data, "Response missing 'user' key"
    user = data["user"]
    for field in ("email", "username", "token", "bio", "image"):
        assert field in user, f"User object missing '{field}'"
    token = user["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # ---------- 2. Create article ----------
    article_payload = {
        "article": {
            "title": "Delete Comment Test",
            "description": "Testing comment deletion",
            "body": "Body of the article",
            "tagList": []
        }
    }
    r = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert r.status_code in (200, 201), f"Article creation failed: {r.status_code} {r.text}"
    article_data = r.json()
    # UnwrappedArticleResponse returns fields directly
    for field in ("slug", "title", "description", "body", "id"):
        assert field in article_data, f"Article response missing '{field}'"
    slug = article_data["slug"]
    assert isinstance(slug, str) and slug, "Slug is not a non‑empty string"

    # ---------- 3. Create comment ----------
    comment_payload = {
        "comment": {
            "body": "Comment to delete"
        }
    }
    r = requests.post(f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=auth_headers)
    assert r.status_code in (200, 201), f"Comment creation failed: {r.status_code} {r.text}"
    comment_resp = r.json()
    assert "article" in comment_resp, "Comment response missing 'article'"
    comments = comment_resp["article"].get("comments", [])
    assert isinstance(comments, list) and len(comments) >= 1, "Comments array missing or empty after creation"
    created_comment = comments[-1]  # the newly added comment is usually last
    assert "id" in created_comment and "body" in created_comment, "Created comment missing fields"
    comment_id = created_comment["id"]
    assert created_comment["body"] == "Comment to delete", "Comment body does not match"

    # ---------- 4. Verify article has exactly 1 comment ----------
    r = requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=auth_headers)
    assert r.status_code == 200, f"Fetching comments failed: {r.status_code} {r.text}"
    comments_data = r.json()
    assert "comments" in comments_data, "Comments response missing 'comments' key"
    comments_list = comments_data["comments"]
    assert isinstance(comments_list, list), "'comments' is not a list"
    assert len(comments_list) == 1, f"Expected 1 comment, got {len(comments_list)}"
    assert comments_list[0]["id"] == comment_id, "Comment ID mismatch"
    assert comments_list[0]["body"] == "Comment to delete", "Comment body mismatch"

    # ---------- 5. Delete the comment ----------
    r = requests.delete(f"{BASE_URL}/articles/{slug}/comments/{comment_id}", headers=auth_headers)
    assert r.status_code == 200, f"Comment deletion failed: {r.status_code} {r.text}"
    delete_resp = r.json()
    # The delete response returns the article with updated comments
    assert "article" in delete
