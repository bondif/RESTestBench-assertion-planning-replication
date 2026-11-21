import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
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
    assert resp.status_code == 201, "user registration must succeed"
    data = resp.json()["user"]
    return data["token"]


def _create_article(token):
    slug = f"article-{uuid.uuid4().hex[:8]}"
    payload = {
        "article": {
            "title": f"Test Article {slug}",
            "description": "Test description",
            "body": "Test body",
            "tagList": [],
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, "article creation must succeed"
    article = resp.json()
    # The unwrapped response contains the slug directly
    return article["slug"]


def _add_comment(token, slug, body="Test comment"):
    payload = {"comment": {"body": body}}
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments", json=payload, headers=headers
    )
    assert resp.status_code in (200, 201), "comment creation must succeed"
    comment = resp.json()["article"]["comments"][0]
    return comment["id"]


def _list_comments(slug):
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    assert resp.status_code == 200, "listing comments must succeed"
    return [c["id"] for c in resp.json().get("comments", [])]


def _delete_comment(token, slug, comment_id):
    headers = {"Authorization": f"Token {token}"}
    resp = requests.delete(
        f"{BASE_URL}/articles/{slug}/comments/{comment_id}", headers=headers
    )
    assert resp.status_code == 200, "comment deletion must succeed"


def test_comment_deletion_removes_comment_from_article_comments_list():
    # Arrange: create user, article and a comment
    token = _register_user()
    slug = _create_article(token)
    comment_id = _add_comment(token, slug)

    # Pre‑condition: comment must be present
    comments_before = _list_comments(slug)
    assert comment_id in comments_before, "comment should appear before deletion"

    # Act: delete the comment
    _delete_comment(token, slug, comment_id)

    # Assert: comment must no longer be present
    comments_after = _list_comments(slug)
    assert comment_id not in comments_after, (
        "Comment deletion should remove the comment from the article's comments list"
    )
