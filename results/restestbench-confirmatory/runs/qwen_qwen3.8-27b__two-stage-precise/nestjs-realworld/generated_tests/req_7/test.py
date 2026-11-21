import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_comment_flow():
    # Create user
    user_payload = {
        "user": {
            "username": "commentuser1",
            "email": "commentuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201

    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create article
    article_payload = {
        "article": {
            "title": "Comment Test Article",
            "description": "Test description",
            "body": "Test body"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201

    article_data = resp.json()
    slug = article_data["slug"]
    assert isinstance(slug, str) and len(slug) > 0

    # Create comment
    comment_payload = {
        "comment": {
            "body": "This is my test comment"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=headers)
    assert resp.status_code == 200

    comment_resp_data = resp.json()
    article_obj = comment_resp_data["article"]
    comments = article_obj["comments"]
    assert isinstance(comments, list) and len(comments) >= 1

    # Get comments
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=headers)
    assert resp.status_code == 200

    get_comments_data = resp.json()
    comments_list = get_comments_data["comments"]
    assert isinstance(comments_list, list)

    # Find the comment with the specific body
    target_comment = None
    for c in comments_list:
        if c.get("body") == "This is my test comment":
            target_comment = c
            break

    assert target_comment is not None
    assert "id" in target_comment
    assert isinstance(target_comment["id"], (int, float))
