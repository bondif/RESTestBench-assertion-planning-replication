import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="function")
def auth_headers():
    """Register a new user and return headers with the JWT token."""
    user_payload = {
        "user": {
            "username": "delcommentuser1",
            "email": "delcommentuser1@test.com",
            "password": "pass123",
        }
    }
    # Register
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code in (200, 201)
    token = resp.json()["user"]["token"]
    return {"Authorization": f"Token {token}"}


def test_delete_comment_flow(auth_headers):
    # 1. Create an article
    article_payload = {
        "article": {
            "title": "Delete Comment Test",
            "description": "Test article for comment deletion",
            "body": "Article body",
            "tagList": [],
        }
    }
    create_article_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=auth_headers
    )
    assert create_article_resp.status_code in (200, 201)
    slug = create_article_resp.json()["slug"]

    # 2. Create a comment on the article
    comment_payload = {"comment": {"body": "Comment to delete"}}
    create_comment_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        json=comment_payload,
        headers=auth_headers,
    )
    assert create_comment_resp.status_code in (200, 201)
    # Extract comment id
    comment = create_comment_resp.json()["article"]["comments"][0]
    comment_id = comment["id"]

    # 3. Verify the article has 1 comment
    get_comments_resp = requests.get(
        f"{BASE_URL}/articles/{slug}/comments", headers=auth_headers
    )
    assert get_comments_resp.status_code == 200
    comments = get_comments_resp.json()["comments"]
    assert len(comments) == 1  # The article has 1 comment.

    # 4. Delete the comment
    delete_resp = requests.delete(
        f"{BASE_URL}/articles/{slug}/comments/{comment_id}", headers=auth_headers
    )
    assert delete_resp.status_code == 200  # The response status is 200.

    # 5. Verify the comment is gone
    after_delete_resp = requests.get(
        f"{BASE_URL}/articles/{slug}/comments", headers=auth_headers
    )
    assert after_delete_resp.status_code == 200
    remaining_comments = after_delete_resp.json()["comments"]
    # The comments array is empty or does not contain the deleted comment body.
    assert not any(c.get("body") == "Comment to delete" for c in remaining_comments)
