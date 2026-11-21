import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_delete_comment_flow():
    # Step 1: Create a user
    user_payload = {
        "user": {
            "username": "delcommentuser1",
            "email": "delcommentuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"
    user_data = resp.json()
    assert "user" in user_data
    token = user_data["user"]["token"]
    assert token, "Token should not be empty"

    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "Delete Comment Test",
            "description": "Test article for comment deletion",
            "body": "This is a test article body."
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"
    article_data = resp.json()
    assert "slug" in article_data
    slug = article_data["slug"]
    assert slug, "Slug should not be empty"

    # Step 3: Create a comment
    comment_payload = {
        "comment": {
            "body": "Comment to delete"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=auth_headers)
    assert resp.status_code in [200, 201], f"Expected 200 or 201, got {resp.status_code}: {resp.text}"
    comment_response = resp.json()
    
    # Extract comment id from response
    # The response structure is ArticleWithCommentsResponse: { "article": { ..., "comments": [...] } }
    article_obj = comment_response.get("article", {})
    comments = article_obj.get("comments", [])
    assert len(comments) >= 1, f"Expected at least 1 comment, got {len(comments)}"
    comment_id = comments[0]["id"]
    assert comment_id is not None, "Comment ID should not be None"

    # Step 4: Verify the article has 1 comment
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=auth_headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    comments_data = resp.json()
    assert "comments" in comments_data
    assert len(comments_data["comments"]) == 1, f"Expected 1 comment, got {len(comments_data['comments'])}"
    assert comments_data["comments"][0]["body"] == "Comment to delete"

    # Step 5: Delete the comment
    resp = requests.delete(f"{BASE_URL}/articles/{slug}/comments/{comment_id}", headers=auth_headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"

    # Step 6: Verify the comment is deleted
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=auth_headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    comments_data = resp.json()
    assert "comments" in comments_data
    comments_list = comments_data["comments"]
    
    # Verify the comments array is empty or does not contain the deleted comment body
    if len(comments_list) > 0:
        for comment in comments_list:
            assert comment["body"] != "Comment to delete", "Deleted comment should not be present"
    # The requirement says "empty or does not contain the deleted comment body"
    # So we check that the specific comment is not there
    deleted_comment_bodies = [c["body"] for c in comments_list]
    assert "Comment to delete" not in deleted_comment_bodies, "Deleted comment body should not be in the comments list"
