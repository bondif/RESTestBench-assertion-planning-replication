import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_article_taglist_stored_and_persisted_as_simple_array():
    # Generate unique identifiers to avoid conflicts
    unique_id = str(uuid.uuid4())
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
    register_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_resp.status_code == 201, f"Registration failed: {register_resp.text}"
    token = register_resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article with a specific tagList
    tags = ["tag1", "tag2", "tag3"]
    article_payload = {
        "article": {
            "title": f"Test Article {unique_id}",
            "description": "Test description",
            "body": "Test body",
            "tagList": tags
        }
    }
    create_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.text}"
    
    created_article = create_resp.json()
    slug = created_article["slug"]
    
    # Assertion 1: The article's tagList is correctly stored.
    assert created_article["tagList"] == tags, f"tagList not correctly stored in creation response. Expected {tags}, got {created_article['tagList']}"
    
    # Assertion 3: The article's tagList is represented as a simple-array.
    assert isinstance(created_article["tagList"], list), "tagList is not a list"
    assert all(isinstance(tag, str) for tag in created_article["tagList"]), "tagList items are not all strings"

    # Step 3: Retrieve the article to verify persistence
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_resp.status_code == 200, f"Article retrieval failed: {get_resp.text}"
    
    retrieved_article = get_resp.json()["article"]
    
    # Assertion 2: The article's tagList is persisted.
    assert retrieved_article["tagList"] == tags, f"tagList not persisted. Expected {tags}, got {retrieved_article['tagList']}"
    
    # Re-verify simple-array structure on retrieved data
    assert isinstance(retrieved_article["tagList"], list), "Retrieved tagList is not a list"
    assert all(isinstance(tag, str) for tag in retrieved_article["tagList"]), "Retrieved tagList items are not all strings"
