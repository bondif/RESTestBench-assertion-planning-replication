import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def test_empty_feed_when_user_follows_nobody():
    """
    Verify that an empty feed is returned when a user follows nobody.
    
    Steps:
    1. Register a new user (who follows nobody)
    2. Call GET /articles/feed with the new user's token
    3. Assert that the response is 200
    4. Assert that the articles list is empty
    5. Assert that articlesCount is 0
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
    user = user_data["user"]
    token = user["token"]
    assert token, "Token should not be empty"
    
    # Step 2: Call GET /articles/feed with the new user's token
    headers = {
        "Authorization": f"Token {token}"
    }
    
    feed_response = requests.get(f"{BASE_URL}/articles/feed", headers=headers)
    
    # Step 3: Assert that the response is 200
    assert feed_response.status_code == 200, f"Feed request failed: {feed_response.text}"
    
    # Step 4: Assert that the articles list is empty
    feed_data = feed_response.json()
    assert "articles" in feed_data, "Response should contain 'articles' key"
    assert "articlesCount" in feed_data, "Response should contain 'articlesCount' key"
    
    articles = feed_data["articles"]
    articles_count = feed_data["articlesCount"]
    
    # Step 5: Assert that the articles list is empty and count is 0
    assert isinstance(articles, list), "articles should be a list"
    assert len(articles) == 0, f"Expected empty articles list, but got {len(articles)} articles"
    assert articles_count == 0, f"Expected articlesCount to be 0, but got {articles_count}"
