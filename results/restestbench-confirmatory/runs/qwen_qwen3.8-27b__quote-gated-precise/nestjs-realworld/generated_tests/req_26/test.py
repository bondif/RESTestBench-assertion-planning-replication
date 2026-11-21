import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_multiple_comments_persistence():
    # Create user1
    user_payload = {
        "user": {
            "username": "multicommentuser1",
            "email": "multicommentuser1@test.com",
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
            "title": "Multi Comment Article",
            "description": "An article for testing multiple comments",
            "body": "This is the body of the article."
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    slug = resp.json()["slug"]

    # Add three comments
    comments = ["First comment", "Second comment", "Third comment"]
    for comment_body in comments:
        comment_payload = {"comment": {"body": comment_body}}
        resp = requests.post(f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=headers)
        assert resp.status_code in [200, 201], f"Comment creation failed: {resp.text}"

    # GET comments
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    assert resp.status_code == 200, f"GET comments failed: {resp.text}"
    data = resp.json()
    returned_comments = data["comments"]

    # Assertion 1: Exactly 3 comments
    assert len(returned_comments) == 3, f"Expected 3 comments, got {len(returned_comments)}"

    # Assertion 2: Unique ids
    ids = [c["id"] for c in returned_comments]
    assert len(ids) == len(set(ids)), f"Duplicate comment ids found: {ids}"

    # Assertion 3: Bodies preserved correctly
    returned_bodies = [c["body"] for c in returned_comments]
    assert set(returned_bodies) == set(comments), f"Comment bodies mismatch: {returned_bodies} vs {comments}"
