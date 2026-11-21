import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_article_creation_associates_author():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    
    user_data = register_response.json()["user"]
    token = user_data["token"]
    created_username = user_data["username"]

    # Step 2: Create an article
    article_title = f"Test Article {unique_id}"
    article_description = f"Description for {unique_id}"
    article_body = f"Body for {unique_id}"
    
    article_payload = {
        "article": {
            "title": article_title,
            "description": article_description,
            "body": article_body,
            "tagList": ["test"]
        }
    }
    
    headers = {
        "Authorization": f"Token {token}"
    }
    
    create_article_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_article_response.status_code == 201, f"Article creation failed: {create_article_response.text}"
    
    article_data = create_article_response.json()
    
    # Step 3: Verify the article is associated with the author
    # The response schema for POST /articles (UnwrappedArticleResponse) does not explicitly list 'author' in the provided schema snippet,
    # but the requirement states "Verify article creation correctly associates the article with its author".
    # Typically, the Conduit API returns the full Article object which includes 'author'.
    # If 'author' is not in the direct response, we might need to fetch it.
    # However, looking at the schema "UnwrappedArticleResponse", it lists properties like id, slug, title, etc., but NOT 'author'.
    # Let's check the "Article" schema which DOES have 'author'.
    # The response for POST /articles is "UnwrappedArticleResponse".
    # If the API returns the full article object, 'author' should be there.
    # If not, we should fetch the article by slug to verify.
    
    slug = article_data.get("slug")
    assert slug is not None, "Slug not found in article creation response"
    
    # Fetch the article to ensure we have the full object with author details
    get_article_response = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_article_response.status_code == 200, f"Failed to fetch article: {get_article_response.text}"
    
    fetched_article = get_article_response.json()["article"]
    
    # Assert that the author is correctly associated
    assert "author" in fetched_article, "Author field missing from article"
    author = fetched_article["author"]
    assert author["username"] == created_username, f"Author username mismatch: expected {created_username}, got {author['username']}"
