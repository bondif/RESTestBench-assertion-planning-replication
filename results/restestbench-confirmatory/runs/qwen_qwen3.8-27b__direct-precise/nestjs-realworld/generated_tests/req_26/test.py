import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_multiple_comments_persistence():
    """
    Test that multiple comments can be created on an article and are correctly
    persisted and returned with unique IDs and preserved bodies.
    """
    # Step 1: Create user1
    user_data = {
        "user": {
            "username": "multicommentuser1",
            "email": "multicommentuser1@test.com",
            "password": "pass123"
        }
    }
    response = requests.post(f"{BASE_URL}/users", json=user_data)
    assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.text}"
    user_response = response.json()
    assert "user" in user_response
    token = user_response["user"]["token"]
    assert token, "Token should not be empty"
    
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_data = {
        "article": {
            "title": "Multi Comment Article",
            "description": "An article for testing multiple comments",
            "body": "This is the body of the article for testing multiple comments."
        }
    }
    response = requests.post(f"{BASE_URL}/articles", json=article_data, headers=auth_headers)
    assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.text}"
    article_response = response.json()
    assert "slug" in article_response
    slug = article_response["slug"]
    assert slug, "Slug should not be empty"

    # Step 3: Add three comments
    comments_to_add = [
        "First comment",
        "Second comment",
        "Third comment"
    ]
    
    for comment_body in comments_to_add:
        comment_data = {
            "comment": {
                "body": comment_body
            }
        }
        response = requests.post(
            f"{BASE_URL}/articles/{slug}/comments",
            json=comment_data,
            headers=auth_headers
        )
        assert response.status_code in [200, 201], f"Expected 200 or 201, got {response.status_code}: {response.text}"

    # Step 4: GET /api/articles/{slug}/comments
    response = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    
    comments_response = response.json()
    assert "comments" in comments_response, "Response should contain 'comments' key"
    comments = comments_response["comments"]
    
    # Verify 3 comments are returned
    assert len(comments) == 3, f"Expected 3 comments, got {len(comments)}"
    
    # Verify each comment has a unique id (no duplicates)
    comment_ids = [comment["id"] for comment in comments]
    assert len(comment_ids) == len(set(comment_ids)), f"Comment IDs are not unique: {comment_ids}"
    
    # Verify the comment bodies are preserved correctly
    comment_bodies = [comment["body"] for comment in comments]
    for expected_body in comments_to_add:
        assert expected_body in comment_bodies, f"Expected comment body '{expected_body}' not found in {comment_bodies}"
    
    # Verify each comment has required fields
    for comment in comments:
        assert "id" in comment, "Comment should have 'id' field"
        assert "body" in comment, "Comment should have 'body' field"
        assert "author" in comment, "Comment should have 'author' field"
        assert "created" in comment, "Comment should have 'created' field"
        assert "updated" in comment, "Comment should have 'updated' field"
        assert isinstance(comment["id"], int), "Comment id should be an integer"
        assert isinstance(comment["body"], str), "Comment body should be a string"
