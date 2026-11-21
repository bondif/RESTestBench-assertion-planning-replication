import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_create_and_get_article_comment():
    # Create a user
    user_payload = {
        "user": {
            "username": "commentuser1",
            "email": "commentuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code in [200, 201], f"User creation failed: {resp.text}"
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create an article
    article_payload = {
        "article": {
            "title": "Comment Test Article",
            "description": "Test description",
            "body": "Test body"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code in [200, 201], f"Article creation failed: {resp.text}"
    slug = resp.json()["slug"]

    # Create a comment on the article
    comment_payload = {
        "comment": {
            "body": "This is my test comment"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=headers)
    
    # Verify response status is 200
    assert resp.status_code == 200, f"Expected status 200, got {resp.status_code}: {resp.text}"
    
    # Verify the response article has comments array with length >= 1
    article_data = resp.json()["article"]
    comments = article_data.get("comments", [])
    assert len(comments) >= 1, f"Expected at least 1 comment, got {len(comments)}"

    # GET the comments for the article
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=headers)
    
    # Verify status 200
    assert resp.status_code == 200, f"Expected status 200, got {resp.status_code}: {resp.text}"
    
    # Verify the comments array contains a comment with body 'This is my test comment'
    comments_data = resp.json()["comments"]
    found_comment = None
    for comment in comments_data:
        if comment.get("body") == "This is my test comment":
            found_comment = comment
            break
    
    assert found_comment is not None, "Comment with body 'This is my test comment' not found in comments array"
    
    # Verify the comment has an 'id' field that is a number
    assert "id" in found_comment, "Comment does not have an 'id' field"
    assert isinstance(found_comment["id"], (int, float)), f"Comment 'id' is not a number: {found_comment['id']}"
