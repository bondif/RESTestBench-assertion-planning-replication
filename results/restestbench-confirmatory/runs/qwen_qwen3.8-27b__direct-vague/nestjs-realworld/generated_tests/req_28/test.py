```python
import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def register_user(username, email, password):
    """Register a new user and return the token."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    response = requests.post(f"{BASE_URL}/users", json=payload)
    assert response.status_code == 201, f"Failed to register user: {response.text}"
    data = response.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"]


def create_article(token, title, description, body, tag_list=None):
    """Create an article and return the article data."""
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body
        }
    }
    if tag_list:
        payload["article"]["tagList"] = tag_list
    
    headers = {
        "Authorization": f"Token {token}"
    }
    response = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert response.status_code == 201, f"Failed to create article: {response.text}"
    return response.json()


def test_any_authenticated_user_can_update_and_delete_any_article():
    """
    Verify that any authenticated user can update and delete any article
    (no authorization check - security vulnerability).
    
    This test demonstrates the security vulnerability where:
    1. User A creates an article
    2. User B (a different authenticated user) can update User A's article
    3. User B can delete User A's article
    
    In a properly secured API, User B should NOT be able to modify or delete
    User A's articles.
    """
    # Generate unique identifiers for this test run
    unique_id = str(uuid.uuid4())[:8]
    
    # Register User A (the article owner)
    user_a_username = f"testuser_a_{unique_id}"
    user_a_email = f"testuser_a_{unique_id}@example.com"
    user_a_password = "Password123!"
    
    token_a = register_user(user_a_username, user_a_email, user_a_password)
    assert token_a, "User A token should not be empty"
    
    # Register User B (the attacker/other user)
    user_b_username = f"testuser_b_{unique_id}"
    user_b_email = f"testuser_b_{unique_id}@example.com"
    user_b_password = "Password123!"
    
    token_b = register_user(user_b_username, user_b_email, user_b_password)
    assert token_b, "User B token should not be empty"
    
    # User A creates an article
    article_title = f"Test Article by User A {unique_id}"
    article_description = f"Description for test article {unique_id}"
    article_body = f"Body content for test article {unique_id}"
    
    article_data = create_article(
        token_a,
        article_title,
        article_description,
        article_body,
        tag_list=["test", "security"]
    )
    
    assert "slug" in article_data, "Article response should contain slug"
    article_slug = article_data["slug"]
    assert article_slug, "Article slug should not be empty"
    
    # Verify the article was created by User A
    assert article_data.get("title") == article_title
    assert article_data.get("description") == article_description
    assert article_data.get("body") == article_body
    
    # Now User B attempts to UPDATE User A's article
    # This should FAIL in a properly secured API, but the requirement says
    # it should SUCCEED (demonstrating the vulnerability)
    update_payload = {
        "article": {
            "title": f"Hacked Title by User B {unique_id}",
            "description": f"Hacked description by User B {unique_id}",
            "body": f"Hacked body by User B {unique_id}"
        }
    }
    
    headers_b = {
        "Authorization": f"Token {token_b}"
    }
    
    update_response = requests.put(
        f"{BASE_URL}/articles/{article_slug}",
        json=update_payload,
        headers=headers_b
    )
    
    # The vulnerability means this should succeed (200)
    # In a secure API, this would return 403 or 404
    assert update_response.status_code == 200, (
        f"Expected User B to be able to update User A's article (vulnerability). "
        f"Got status {update_response.status_code}: {update_response.text}"
    )
    
    update_data = update_response.json()
    assert "article" in update_data, "Update response should contain article"
    updated_article = update_data["article"]
    
    # Verify the article was actually updated by User B
    assert updated_article["title"] == f"Hacked Title by User B {unique_id}", (
        f"Article title should be updated by User B. Got: {updated_article.get('title')}"
    )
    assert updated_article["description"] == f"Hacked description by User B {unique_id}", (
        f"Article description should be updated by User B. Got: {updated_article.get('description')}"
    )
    assert updated_article["body"] == f"Hacked body by User B {unique_id}", (
        f"Article body should be updated by User B. Got: {updated_article.get('body')}"
    )
    
    # Now User B attempts to DELETE User A's article
    # This should also FAIL in a properly secured API
    delete_response = requests.delete(
        f"{BASE_URL}/articles/{article_slug}",
        headers=headers_b
    )
    
    # The vulnerability means this should succeed (200)
    assert delete_response.status_code == 200, (
        f"Expected User B to be able to delete User A's article (vulnerability). "
        f"Got status {delete_response.status_code}: {delete_response.text}"
    )
    
    # Verify the article is actually deleted by trying to GET it
    get_response = requests.get(f"{BASE_URL}/articles/{article_slug}")
    assert get_response.status_code == 404, (
        f"Article should be deleted and return 404. Got status {get_response.status_code}"
    )
    
    # Additional verification: User A should also not be able to access the deleted article
