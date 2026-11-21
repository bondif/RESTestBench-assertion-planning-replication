import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_delete_comment_flow():
    # Create user
    user_payload = {
        "user": {
            "username": "delcommentuser1",
            "email": "delcommentuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"User creation failed: {resp.text}"
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create article
    article_payload = {
        "article": {
            "title": "Delete Comment Test",
            "description": "Test description",
            "body": "Test body"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    slug = resp.json()["slug"]

    # Create comment
    comment_payload = {
        "comment": {
            "body": "Comment to delete"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=headers)
    assert resp.status_code in [200, 201], f"Comment creation failed: {resp.text}"
    comment_id = resp.json()["article"]["comments"][0]["id"]

    # Verify article has 1 comment
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    assert resp.status_code == 200, f"Get comments failed: {resp.text}"
    comments = resp.json()["comments"]
    assert len(comments) == 1, f"Expected 1 comment, got {len(comments)}"

    # Delete comment
    resp = requests.delete(f"{BASE_URL}/articles/{slug}/comments/{comment_id}", headers=headers)
    assert resp.status_code == 200, f"Delete comment failed: {resp.text}"

    # Verify comments array is empty or does not contain the deleted comment body
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    assert resp.status_code == 200, f"Get comments after delete failed: {resp.text}"
    comments = resp.json()["comments"]
    assert len(comments) == 0 or all(c["body"] != "Comment to delete" for c in comments), \
        f"Deleted comment still present: {comments}"
