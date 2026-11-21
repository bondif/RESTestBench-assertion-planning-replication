import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def register_user():
    """Register a new user and return the token."""
    unique_suffix = str(uuid.uuid4())[:8]
    username = f"testuser_{unique_suffix}"
    email = f"test_{unique_suffix}@example.com"
    password = "TestPassword123!"
    
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    response = requests.post(f"{BASE_URL}/users", json=payload)
    assert response.status_code == 201, f"User registration failed: {response.text}"
    data = response.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"]


def create_article(token, title=None):
    """Create a new article and return the slug."""
    if title is None:
        title = f"Test Article {str(uuid.uuid4())[:8]}"
    
    payload = {
        "article": {
            "title": title,
            "description": "Test description",
            "body": "Test body content",
            "tagList": ["test"]
        }
    }
    
    headers = {
        "Authorization": f"Token {token}"
    }
    
    response = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert response.status_code == 201, f"Article creation failed: {response.text}"
    data = response.json()
    assert "slug" in data
    return data["slug"]


def add_comment(token, slug, body):
    """Add a comment to an article and return the response."""
    payload = {
        "comment": {
            "body": body
        }
    }
    
    headers = {
        "Authorization": f"Token {token}"
    }
    
    response = requests.post(f"{BASE_URL}/articles/{slug}/comments", json=payload, headers=headers)
    assert response.status_code in [200, 201], f"Comment creation failed: {response.text}"
    return response.json()


def test_multiple_comments_with_unique_ids():
    """
    Verify that multiple comments can be added to the same article 
    and that each comment has a unique ID.
    """
    # Step 1: Register a new user
    token = register_user()
    
    # Step 2: Create a new article
    slug = create_article(token)
    
    # Step 3: Add multiple comments to the same article
    num_comments = 3
    comment_bodies = [f"Test comment {i}" for i in range(num_comments)]
    comment_ids = []
    
    for i, body in enumerate(comment_bodies):
        response_data = add_comment(token, slug, body)
        
        # Verify response structure
        assert "article" in response_data, f"Response missing 'article' key: {response_data}"
        article_data = response_data["article"]
        assert "comments" in article_data, f"Article missing 'comments' key: {article_data}"
        comments = article_data["comments"]
        
        # Verify the new comment is in the list
        assert len(comments) > 0, "No comments found in response"
        
        # Find the comment we just added (should be the last one or match by body)
        found_comment = None
        for comment in comments:
            if comment.get("body") == body:
                found_comment = comment
                break
        
        assert found_comment is not None, f"Comment with body '{body}' not found in response"
        
        # Verify comment has an ID
        assert "id" in found_comment, f"Comment missing 'id' field: {found_comment}"
        assert isinstance(found_comment["id"], int), f"Comment ID is not an integer: {found_comment['id']}"
        
        comment_ids.append(found_comment["id"])
    
    # Step 4: Verify all comment IDs are unique
    assert len(comment_ids) == num_comments, f"Expected {num_comments} comments, got {len(comment_ids)}"
    assert len(set(comment_ids)) == num_comments, f"Comment IDs are not unique: {comment_ids}"
    
    # Step 5: Verify by fetching all comments for the article
    headers = {
        "Authorization": f"Token {token}"
    }
    response = requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=headers)
    assert response.status_code == 200, f"Failed to fetch comments: {response.text}"
    
    data = response.json()
    assert "comments" in data, f"Response missing 'comments' key: {data}"
    all_comments = data["comments"]
    
    # Verify we have at least the comments we added
    assert len(all_comments) >= num_comments, f"Expected at least {num_comments} comments, got {len(all_comments)}"
    
    # Extract all IDs from the fetched comments
    fetched_ids = [c["id"] for c in all_comments if "id" in c]
    
    # Verify all IDs are unique in the full list
    assert len(fetched_ids) == len(set(fetched_ids)), f"Comment IDs are not unique in full list: {fetched_ids}"
    
    # Verify our specific comments are present with their IDs
    for cid in comment_ids:
        assert cid in fetched_ids, f"Comment ID {cid} not found in fetched comments"
