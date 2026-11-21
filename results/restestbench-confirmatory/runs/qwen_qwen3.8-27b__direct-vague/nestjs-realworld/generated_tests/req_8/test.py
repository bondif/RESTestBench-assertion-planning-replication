import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_string(prefix="test"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def register_user():
    """Register a new user and return the token."""
    username = generate_unique_string("user")
    email = f"{username}@test.com"
    password = "password123"
    
    response = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password
            }
        }
    )
    assert response.status_code == 201, f"User registration failed: {response.text}"
    data = response.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"], username


def create_article(token, title=None, description=None, body=None):
    """Create a new article and return the slug."""
    if title is None:
        title = generate_unique_string("article")
    if description is None:
        description = "Test description"
    if body is None:
        body = "Test body content"
    
    response = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": {
                "title": title,
                "description": description,
                "body": body,
                "tagList": ["test"]
            }
        }
    )
    assert response.status_code == 201, f"Article creation failed: {response.text}"
    data = response.json()
    assert "slug" in data
    return data["slug"]


def create_comment(token, slug, body=None):
    """Create a comment on an article and return the comment ID."""
    if body is None:
        body = generate_unique_string("comment")
    
    response = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        headers={"Authorization": f"Token {token}"},
        json={
            "comment": {
                "body": body
            }
        }
    )
    assert response.status_code in [200, 201], f"Comment creation failed: {response.text}"
    data = response.json()
    assert "article" in data
    assert "comments" in data["article"]
    # Find the comment we just created
    comments = data["article"]["comments"]
    assert len(comments) > 0
    # The new comment should be in the list
    for comment in comments:
        if comment.get("body") == body:
            return comment["id"]
    # If not found by body, assume it's the last one
    return comments[-1]["id"]


def get_article_comments(slug):
    """Get all comments for an article."""
    response = requests.get(
        f"{BASE_URL}/articles/{slug}/comments"
    )
    assert response.status_code == 200, f"Failed to get comments: {response.text}"
    data = response.json()
    assert "comments" in data
    return data["comments"]


def delete_comment(token, slug, comment_id):
    """Delete a comment from an article."""
    response = requests.delete(
        f"{BASE_URL}/articles/{slug}/comments/{comment_id}",
        headers={"Authorization": f"Token {token}"}
    )
    return response


def test_comment_deletion_removes_comment_from_article_comments_list():
    """
    Verify that deleting a comment removes it from the article's comments list.
    
    Steps:
    1. Register a new user
    2. Create a new article
    3. Create a comment on the article
    4. Verify the comment appears in the article's comments list
    5. Delete the comment
    6. Verify the comment is no longer in the article's comments list
    """
    # Step 1: Register a new user
    token, username = register_user()
    
    # Step 2: Create a new article
    slug = create_article(token)
    
    # Step 3: Create a comment on the article
    comment_body = generate_unique_string("comment")
    comment_id = create_comment(token, slug, comment_body)
    
    # Step 4: Verify the comment appears in the article's comments list
    comments_before = get_article_comments(slug)
    comment_ids_before = [c["id"] for c in comments_before]
    assert comment_id in comment_ids_before, f"Comment {comment_id} not found in comments list before deletion"
    
    # Step 5: Delete the comment
    response = delete_comment(token, slug, comment_id)
    assert response.status_code == 200, f"Comment deletion failed: {response.text}"
    
    # Step 6: Verify the comment is no longer in the article's comments list
    comments_after = get_article_comments(slug)
    comment_ids_after = [c["id"] for c in comments_after]
    assert comment_id not in comment_ids_after, f"Comment {comment_id} still present in comments list after deletion"
    
    # Additional verification: check that the comment body is also not present
    comment_bodies_after = [c["body"] for c in comments_after]
    assert comment_body not in comment_bodies_after, f"Comment body '{comment_body}' still present in comments list after deletion"
