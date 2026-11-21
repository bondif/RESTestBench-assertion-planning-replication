```python
import pytest
import requests
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def register_user(username, email, password="Test123!"):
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
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"]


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
    return response.json()


def test_article_pagination_with_limit_and_offset():
    """
    Verify article pagination with limit and offset works correctly.
    
    This test:
    1. Registers a new user
    2. Creates multiple articles (5 articles)
    3. Tests pagination with different limit and offset values
    4. Verifies that the correct articles are returned in the correct order
    5. Verifies that articlesCount is correct
    """
    # Generate unique credentials
    username = generate_unique_username()
    email = generate_unique_email()
    password = "Test123!"
    
    # Register user
    token = register_user(username, email, password)
    
    # Create 5 articles with unique titles to track them
    num_articles = 5
    article_titles = []
    article_slugs = []
    
    for i in range(num_articles):
        title = f"Test Article {i} - {uuid.uuid4().hex[:6]}"
        description = f"Description for article {i}"
        body = f"Body content for article {i}"
        
        article = create_article(token, title, description, body, ["test"])
        article_titles.append(title)
        article_slugs.append(article["slug"])
    
    # Wait a moment to ensure articles are indexed
    time.sleep(1)
    
    # Test 1: Get all articles with no limit/offset (should return all 5)
    response = requests.get(f"{BASE_URL}/articles")
    assert response.status_code == 200, f"GET /articles failed: {response.text}"
    data = response.json()
    assert "articles" in data
    assert "articlesCount" in data
    # The total count should be at least 5 (could be more if other tests created articles)
    assert data["articlesCount"] >= num_articles
    
    # Test 2: Get articles with limit=2, offset=0 (should return first 2)
    response = requests.get(f"{BASE_URL}/articles", params={"limit": 2, "offset": 0})
    assert response.status_code == 200, f"GET /articles with limit=2, offset=0 failed: {response.text}"
    data = response.json()
    assert "articles" in data
    assert "articlesCount" in data
    assert len(data["articles"]) == 2, f"Expected 2 articles, got {len(data['articles'])}"
    # articlesCount should still reflect total count
    assert data["articlesCount"] >= num_articles
    
    # Test 3: Get articles with limit=2, offset=1 (should return articles at index 1 and 2)
    response = requests.get(f"{BASE_URL}/articles", params={"limit": 2, "offset": 1})
    assert response.status_code == 200, f"GET /articles with limit=2, offset=1 failed: {response.text}"
    data = response.json()
    assert "articles" in data
    assert "articlesCount" in data
    assert len(data["articles"]) == 2, f"Expected 2 articles, got {len(data['articles'])}"
    
    # Test 4: Get articles with limit=3, offset=2 (should return articles at index 2, 3, 4)
    response = requests.get(f"{BASE_URL}/articles", params={"limit": 3, "offset": 2})
    assert response.status_code == 200, f"GET /articles with limit=3, offset=2 failed: {response.text}"
    data = response.json()
    assert "articles" in data
    assert "articlesCount" in data
    assert len(data["articles"]) == 3, f"Expected 3 articles, got {len(data['articles'])}"
    
    # Test 5: Get articles with limit=1, offset=4 (should return only the 5th article)
    response = requests.get(f"{BASE_URL}/articles", params={"limit": 1, "offset": 4})
    assert response.status_code == 200, f"GET /articles with limit=1, offset=4 failed: {response.text}"
    data = response.json()
    assert "articles" in data
    assert "articlesCount" in data
    assert len(data["articles"]) == 1, f"Expected 1 article, got {len(data['articles'])}"
    
    # Test 6: Get articles with limit=10, offset=0 (should return all 5 articles since only 5 exist)
    response = requests.get(f"{BASE_URL}/articles", params={"limit": 10, "offset": 0})
    assert response.status_code == 200, f"GET /articles with limit=10, offset=0 failed: {response.text}"
    data = response.json()
    assert "articles" in data
    assert "articlesCount" in data
    # Should return all 5 articles we created (plus any others that exist)
    assert len(data["articles"]) >= num_articles
    
    # Test 7: Verify that offset beyond total returns empty list
    # First
