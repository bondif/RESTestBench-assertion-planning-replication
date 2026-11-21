import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def test_article_deletion_removes_article_from_system():
    """
    Verify that deleting an article removes it from the system.
    
    Steps:
    1. Register a new user
    2. Create an article as that user
    3. Verify the article exists (GET /articles/{slug})
    4. Delete the article (DELETE /articles/{slug})
    5. Verify the article is no longer accessible (GET /articles/{slug} should return 404 or similar error)
    """
    
    # Step 1: Register a new user
    username = generate_unique_username()
    email = generate_unique_email()
    password = "TestPassword123!"
    
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    
    user_data = register_response.json()
    assert "user" in user_data, "Response should contain 'user' key"
    token = user_data["user"]["token"]
    assert token, "Token should not be empty"
    
    # Step 2: Create an article
    article_title = f"Test Article {uuid.uuid4().hex[:8]}"
    article_description = "This is a test article for deletion verification"
    article_body = "This is the body of the test article."
    
    article_payload = {
        "article": {
            "title": article_title,
            "description": article_description,
            "body": article_body,
            "tagList": ["test", "deletion"]
        }
    }
    
    headers = {"Authorization": f"Token {token}"}
    
    create_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    
    article_data = create_response.json()
    assert "slug" in article_data, "Created article should have a slug"
    slug = article_data["slug"]
    assert slug, "Slug should not be empty"
    
    # Step 3: Verify the article exists
    get_article_response = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_article_response.status_code == 200, f"Article should exist before deletion: {get_article_response.text}"
    
    article_before = get_article_response.json()
    assert "article" in article_before, "Response should contain 'article' key"
    assert article_before["article"]["slug"] == slug
    assert article_before["article"]["title"] == article_title
    
    # Step 4: Delete the article
    delete_response = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert delete_response.status_code == 200, f"Article deletion failed: {delete_response.text}"
    
    # Step 5: Verify the article is no longer accessible
    # The article should no longer be retrievable
    get_deleted_article_response = requests.get(f"{BASE_URL}/articles/{slug}")
    
    # The article should return a 404 or similar error indicating it's not found
    # In the Conduit API, deleted articles typically return 404
    assert get_deleted_article_response.status_code == 404, \
        f"Deleted article should not be accessible, expected 404 but got {get_deleted_article_response.status_code}: {get_deleted_article_response.text}"
    
    # Additionally, verify the article is not in the global articles list
    # Filter by author to check
    articles_response = requests.get(f"{BASE_URL}/articles", params={"author": username})
    assert articles_response.status_code == 200, f"Failed to get articles: {articles_response.text}"
    
    articles_data = articles_response.json()
    assert "articles" in articles_data, "Response should contain 'articles' key"
    
    # The deleted article should not be in the list
    article_slugs = [article["slug"] for article in articles_data["articles"]]
    assert slug not in article_slugs, f"Deleted article with slug '{slug}' should not appear in the articles list"
