```python
import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_string(prefix="test"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def register_user(username, email, password):
    """Register a new user and return the token."""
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
    assert "user" in data, "Response does not contain 'user' key"
    user = data["user"]
    assert "token" in user, "User response does not contain 'token'"
    return user["token"]


def create_article(token, title, description, body, tag_list=None):
    """Create an article and return the article data."""
    if tag_list is None:
        tag_list = []
    
    response = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": {
                "title": title,
                "description": description,
                "body": body,
                "tagList": tag_list
            }
        }
    )
    assert response.status_code == 201, f"Article creation failed: {response.text}"
    data = response.json()
    # The response for article creation returns the article directly (unwrapped)
    assert "slug" in data, "Article response does not contain 'slug'"
    return data


def test_comment_creation_adds_comment_to_article_and_can_be_retrieved():
    """
    Verify that:
    1. A comment can be created for an article
    2. The comment is added to the article
    3. The comment can be retrieved via the GET comments endpoint
    """
    # Generate unique identifiers
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"
    
    # Step 1: Register a new user
    token = register_user(username, email, password)
    assert token is not None and len(token) > 0, "Token should not be empty"
    
    # Step 2: Create an article
    article_title = f"Test Article {unique_id}"
    article_description = f"Description for test article {unique_id}"
    article_body = f"Body content for test article {unique_id}"
    
    article = create_article(
        token,
        article_title,
        article_description,
        article_body,
        tag_list=["test", "pytest"]
    )
    
    article_slug = article["slug"]
    assert article_slug is not None and len(article_slug) > 0, "Article slug should not be empty"
    
    # Step 3: Create a comment on the article
    comment_body = f"This is a test comment {unique_id}"
    
    create_comment_response = requests.post(
        f"{BASE_URL}/articles/{article_slug}/comments",
        headers={"Authorization": f"Token {token}"},
        json={
            "comment": {
                "body": comment_body
            }
        }
    )
    
    # Verify comment creation response
    assert create_comment_response.status_code in [200, 201], \
        f"Comment creation failed with status {create_comment_response.status_code}: {create_comment_response.text}"
    
    comment_data = create_comment_response.json()
    
    # The response should contain the article with comments
    # Based on the spec, ArticleWithCommentsResponse has an 'article' key
    assert "article" in comment_data, f"Comment creation response does not contain 'article' key: {comment_data}"
    
    article_with_comments = comment_data["article"]
    
    # Verify the article in the response has the correct slug
    assert article_with_comments.get("slug") == article_slug, \
        f"Article slug in response does not match: {article_with_comments.get('slug')} != {article_slug}"
    
    # Verify comments array exists and contains our comment
    assert "comments" in article_with_comments, "Article response does not contain 'comments' array"
    comments = article_with_comments["comments"]
    assert isinstance(comments, list), "Comments should be a list"
    assert len(comments) >= 1, "Comments array should contain at least one comment"
    
    # Find our comment in the list
    found_comment = None
    for comment in comments:
        if comment.get("body") == comment_body:
            found_comment = comment
            break
    
    assert found_comment is not None, f"Created comment with body '{comment_body}' not found in comments list"
    
    # Verify comment structure
    assert "id" in found_comment, "Comment does not have an 'id' field"
    assert "body" in found_comment, "Comment does not have a 'body' field"
    assert "author" in found_comment, "Comment does not have an 'author' field"
    assert "created" in found_comment, "Comment does not have a 'created' field"
    assert "updated" in found_comment, "Comment does not have an 'updated' field"
    
    comment_id = found_comment["id"]
    assert isinstance(comment_id, int), "Comment id should be an integer"
    
    # Verify author is the current user
    author = found_comment["author"]
    assert author.get("username") == username, \
        f"Comment author username does not match: {author.get('username')} != {username}"
    
    # Step 4: Retrieve comments via GET endpoint
    get_comments_response = requests.get(
        f"{BASE_URL}/articles/{article_slug}/comments",
        headers={"Authorization": f"Token {token}"}
    )
    
    assert get_comments_response.status_code == 200, \
        f"GET comments failed with status {get_comments_response.status_code}: {get_comments_response.text}"
    
    comments_data = get_comments_response.json()
    
    # Verify response structure
    assert "comments" in comments_data, "GET comments response does not contain 'comments' key"
    retrieved_comments = comments_data["comments"]
    assert isinstance(retrieved_comments, list), "Comments should be a list"
    
    # Verify our comment is in the retrieved list
    found_retrieved_comment = None
    for comment in
