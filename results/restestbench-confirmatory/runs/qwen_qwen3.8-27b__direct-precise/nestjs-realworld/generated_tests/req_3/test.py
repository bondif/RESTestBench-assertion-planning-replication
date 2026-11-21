import pytest
import requests
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def test_create_user_and_article():
    # Generate unique username and email to avoid conflicts
    unique_suffix = str(uuid.uuid4())[:8]
    username = f"author1_{unique_suffix}"
    email = f"author1_{unique_suffix}@test.com"
    password = "pass123"

    # Step 1: Create a user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    
    # If user already exists, try to login instead
    if register_response.status_code == 422:
        login_payload = {
            "user": {
                "email": email,
                "password": password
            }
        }
        login_response = requests.post(f"{BASE_URL}/users/login", json=login_payload)
        assert login_response.status_code in [200, 201], f"Login failed with status {login_response.status_code}: {login_response.text}"
        user_data = login_response.json()["user"]
        token = user_data["token"]
    else:
        assert register_response.status_code == 201, f"User registration failed with status {register_response.status_code}: {register_response.text}"
        user_data = register_response.json()["user"]
        token = user_data["token"]
    
    # Verify user data
    assert user_data["username"] == username
    assert user_data["email"] == email
    assert "token" in user_data
    assert len(token) > 0

    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "My Test Article",
            "description": "Test description",
            "body": "Article body content",
            "tagList": ["testing", "nestjs"]
        }
    }
    
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    create_article_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    
    # Verify response status is 201
    assert create_article_response.status_code == 201, f"Article creation failed with status {create_article_response.status_code}: {create_article_response.text}"
    
    # Parse the response
    article_data = create_article_response.json()
    
    # Verify the returned article has 'title' equal to 'My Test Article'
    assert article_data["title"] == "My Test Article", f"Expected title 'My Test Article', got '{article_data['title']}'"
    
    # Verify 'description' equal to 'Test description'
    assert article_data["description"] == "Test description", f"Expected description 'Test description', got '{article_data['description']}'"
    
    # Verify 'tagList' containing 'testing' and 'nestjs'
    assert "testing" in article_data["tagList"], f"Expected 'testing' in tagList, got {article_data['tagList']}"
    assert "nestjs" in article_data["tagList"], f"Expected 'nestjs' in tagList, got {article_data['tagList']}"
    
    # Verify 'slug' starting with 'my-test-article-' (lowercase with hyphen suffix)
    slug = article_data["slug"]
    assert slug.startswith("my-test-article-"), f"Expected slug to start with 'my-test-article-', got '{slug}'"
    
    # Extract the slug
    extracted_slug = slug
    
    # Step 3: Retrieve the article via GET /api/articles/{slug}
    get_article_response = requests.get(f"{BASE_URL}/articles/{extracted_slug}")
    
    # Verify status 200
    assert get_article_response.status_code == 200, f"Article retrieval failed with status {get_article_response.status_code}: {get_article_response.text}"
    
    # Parse the response
    get_article_data = get_article_response.json()
    
    # The GET response wraps the article in an 'article' key
    assert "article" in get_article_data, f"Expected 'article' key in response, got keys: {list(get_article_data.keys())}"
    
    retrieved_article = get_article_data["article"]
    
    # Verify the returned article title is 'My Test Article'
    assert retrieved_article["title"] == "My Test Article", f"Expected title 'My Test Article', got '{retrieved_article['title']}'"
    
    # Additional verification: verify other fields match
    assert retrieved_article["description"] == "Test description"
    assert retrieved_article["body"] == "Article body content"
    assert "testing" in retrieved_article["tagList"]
    assert "nestjs" in retrieved_article["tagList"]
    assert retrieved_article["slug"] == extracted_slug
