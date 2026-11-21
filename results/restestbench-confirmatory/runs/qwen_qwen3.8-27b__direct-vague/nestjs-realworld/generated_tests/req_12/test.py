```python
import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_string(prefix="test"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def register_user():
    """Register a new user and return the token."""
    username = generate_unique_string("user")
    email = f"{username}@test.com"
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


def get_articles_by_tag(tag, token=None):
    """Get articles filtered by tag."""
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    
    response = requests.get(
        f"{BASE_URL}/articles",
        params={"tag": tag},
        headers=headers
    )
    assert response.status_code == 200, f"Get articles by tag failed: {response.text}"
    return response.json()


def delete_article(token, slug):
    """Delete an article."""
    response = requests.delete(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token}"}
    )
    assert response.status_code == 200, f"Article deletion failed: {response.text}"


def test_article_filtering_by_tag():
    """
    Verify that article filtering by tag works correctly.
    
    Steps:
    1. Register a new user
    2. Create an article with a specific tag
    3. Create another article with a different tag
    4. Filter articles by the first tag and verify only the first article is returned
    5. Filter articles by the second tag and verify only the second article is returned
    6. Filter by a non-existent tag and verify no articles are returned
    7. Clean up by deleting the articles
    """
    # Step 1: Register a new user
    token, username = register_user()
    
    # Generate unique tags to avoid conflicts with existing data
    tag1 = generate_unique_string("tag1")
    tag2 = generate_unique_string("tag2")
    non_existent_tag = generate_unique_string("nonexistent")
    
    # Step 2: Create an article with tag1
    article1_title = f"Article with {tag1}"
    article1 = create_article(
        token,
        title=article1_title,
        description=f"Description for {tag1}",
        body=f"Body for {tag1}",
        tag_list=[tag1]
    )
    article1_slug = article1["slug"]
    
    # Step 3: Create another article with tag2
    article2_title = f"Article with {tag2}"
    article2 = create_article(
        token,
        title=article2_title,
        description=f"Description for {tag2}",
        body=f"Body for {tag2}",
        tag_list=[tag2]
    )
    article2_slug = article2["slug"]
    
    try:
        # Step 4: Filter articles by tag1
        result1 = get_articles_by_tag(tag1, token)
        
        # Verify response structure
        assert "articles" in result1, "Response should contain 'articles' key"
        assert "articlesCount" in result1, "Response should contain 'articlesCount' key"
        
        articles1 = result1["articles"]
        count1 = result1["articlesCount"]
        
        # Verify that at least our article is in the results
        assert count1 >= 1, f"Expected at least 1 article with tag {tag1}, got {count1}"
        
        # Find our article in the results
        found_article1 = None
        for article in articles1:
            if article["slug"] == article1_slug:
                found_article1 = article
                break
        
        assert found_article1 is not None, f"Article with slug {article1_slug} not found in tag {tag1} results"
        
        # Verify the article has the correct tag
        assert tag1 in found_article1["tagList"], f"Article should have tag {tag1}"
        
        # Verify all returned articles have the specified tag
        for article in articles1:
            assert tag1 in article["tagList"], f"Article {article['slug']} should have tag {tag1}"
        
        # Step 5: Filter articles by tag2
        result2 = get_articles_by_tag(tag2, token)
        
        articles2 = result2["articles"]
        count2 = result2["articlesCount"]
        
        # Verify that at least our article is in the results
        assert count2 >= 1, f"Expected at least 1 article with tag {tag2}, got {count2}"
        
        # Find our article in the results
        found_article2 = None
        for article in articles2:
            if article["slug"] == article2_slug:
                found_article2 = article
                break
        
        assert found_article2 is not None, f"Article with slug {article2_slug} not found in tag {tag2} results"
        
        # Verify the article has the correct tag
        assert tag2 in found_article2["tagList"], f"Article should have tag {tag2}"
        
        # Verify all returned articles have the specified tag
        for article in articles2:
            assert tag2 in article["tagList"], f"Article {article['slug']} should have tag {tag2}"
        
        # Verify that article1 is NOT in tag2 results
        for article in articles2:
            assert article["slug"]
