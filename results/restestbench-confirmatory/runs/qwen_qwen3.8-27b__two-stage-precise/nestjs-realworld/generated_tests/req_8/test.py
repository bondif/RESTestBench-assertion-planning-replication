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
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}"
    
    user_data = resp.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "Delete Comment Test",
            "description": "Test description",
            "body": "Test body"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}"
    
    article_data = resp.json()
    slug = article_data["slug"]
    assert slug, "Slug should not be empty"

    # Step 3: Create a comment
    comment_payload = {
        "comment": {
            "body": "Comment to delete"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=auth_headers)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}"
    
    comment_response_data = resp.json()
    article_with_comments = comment_response_data["article"]
    comments = article_with_comments["comments"]
    assert len(comments) == 1, f"Expected 1 comment, got {len(comments)}"
    
    comment = comments[0]
    assert comment["body"] == "Comment to delete", f"Expected body 'Comment to delete', got {comment['body']}"
    assert comment["id"] is not None, "Comment id should not be null"
    assert isinstance(comment["id"], int), "Comment id should be an integer"
    comment_id = comment["id"]

    # Step 4: Verify the article has 1 comment via GET /api/articles/{slug}
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    
    article_get_data = resp.json()["article"]
    # Note: The GET /articles/{slug} response schema in the spec doesn't explicitly include comments in the Article schema,
    # but the requirement says "Verify the article has 1 comment". 
    # However, looking at the OpenAPI spec, SingleArticleResponse uses Article schema which does NOT have a comments field.
    # But the requirement explicitly asks to verify this. Let's check if the API returns comments in the article object.
    # If the API doesn't return comments in GET /articles/{slug}, this assertion might fail.
    # Let's re-read the requirement: "Verify the article has 1 comment."
    # And the planned assertion: "GET /api/articles/{slug} returns a 200 status code and the article object contains a comments array with exactly one comment."
    # This implies the API *does* return comments in the article object for GET /articles/{slug}.
    # I will proceed with this assumption based on the planned assertions.
    comments_in_article = article_get_data.get("comments", [])
    assert len(comments_in_article) == 1, f"Expected 1 comment in article, got {len(comments_in_article)}"

    # Step 5: Delete the comment
    resp = requests.delete(f"{BASE_URL}/articles/{slug}/comments/{comment_id}", headers=auth_headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"

    # Step 6: Verify the comments array is empty via GET /api/articles/{slug}/comments
    resp = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    
    comments_after_delete = resp.json()["comments"]
    assert len(comments_after_delete) == 0, f"Expected 0 comments, got {len(comments_after_delete)}"
    
    # Also verify no comment with body 'Comment to delete' exists (redundant if empty, but per assertion)
    for c in comments_after_delete:
        assert c["body"] != "Comment to delete", "Deleted comment body should not be present"
