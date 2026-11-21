```python
import pytest
import requests
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def register_user():
    """Register a new user and return the token."""
    unique_suffix = str(uuid.uuid4())[:8]
    username = f"testuser_{unique_suffix}"
    email = f"test_{unique_suffix}@example.com"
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


def test_feed_pagination_with_limit_and_offset():
    """
    Verify that the feed endpoint supports pagination with limit and offset parameters.
    
    This test:
    1. Registers a new user
    2. Creates multiple articles
    3. Tests that limit parameter restricts the number of articles returned
    4. Tests that offset parameter skips the specified number of articles
    5. Verifies that articlesCount reflects the total count, not the paginated count
    """
    # Register a new user
    token, username = register_user()
    
    # Create 5 articles to test pagination
    num_articles = 5
    slugs = []
    for i in range(num_articles):
        article = create_article(
            token,
            title=f"Test Article {i}",
            description=f"Description for article {i}",
            body=f"Body content for article {i}",
            tag_list=["test"]
        )
        slugs.append(article["slug"])
    
    # Wait a moment to ensure articles are indexed
    time.sleep(1)
    
    # Test 1: Get feed with limit=2, offset=0
    # Should return exactly 2 articles
    response = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
        params={"limit": 2, "offset": 0}
    )
    assert response.status_code == 200, f"Feed request failed: {response.text}"
    data = response.json()
    
    # Verify response structure
    assert "articles" in data, "Response should contain 'articles' key"
    assert "articlesCount" in data, "Response should contain 'articlesCount' key"
    
    # Verify limit is respected
    assert len(data["articles"]) == 2, f"Expected 2 articles with limit=2, got {len(data['articles'])}"
    
    # Verify articlesCount reflects total count (should be at least 5 since we created 5)
    assert data["articlesCount"] >= 5, f"articlesCount should be at least 5, got {data['articlesCount']}"
    
    # Verify each article has required fields
    for article in data["articles"]:
        assert "slug" in article
        assert "title" in article
        assert "description" in article
        assert "body" in article
        assert "tagList" in article
        assert "created" in article
        assert "updated" in article
        assert "favoriteCount" in article
        assert "author" in article
    
    # Test 2: Get feed with limit=2, offset=2
    # Should return the next 2 articles (articles at index 2 and 3)
    response2 = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
        params={"limit": 2, "offset": 2}
    )
    assert response2.status_code == 200, f"Feed request with offset failed: {response2.text}"
    data2 = response2.json()
    
    assert "articles" in data2
    assert "articlesCount" in data2
    
    # Verify limit is respected
    assert len(data2["articles"]) == 2, f"Expected 2 articles with limit=2, offset=2, got {len(data2['articles'])}"
    
    # Verify articlesCount is consistent
    assert data2["articlesCount"] == data["articlesCount"], "articlesCount should be consistent across paginated requests"
    
    # Test 3: Get feed with limit=1, offset=4
    # Should return exactly 1 article (the 5th article)
    response3 = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
        params={"limit": 1, "offset": 4}
    )
    assert response3.status_code == 200, f"Feed request with offset=4 failed: {response3.text}"
    data3 = response3.json()
    
    assert "articles" in data3
    assert "articlesCount" in data3
    
    # Verify limit is respected
    assert len(data3["articles"]) == 1, f"Expected 1 article with limit=1, offset=4, got {len(data3['articles'])}"
    
    # Test 4: Get feed with offset beyond total articles
    # Should return 0 articles
    response4 = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
        params={"limit": 2, "offset": 100}
    )
    assert response4.status_code == 200, f"Feed request with large offset failed: {response4.text}"
    data4 = response4.json()
    
    assert "articles" in data4
    assert "articlesCount" in data4
    
    # Should return no articles when offset exceeds total
    assert len(data4["articles"]) == 0, f"Expected 0 articles with offset=100, got
