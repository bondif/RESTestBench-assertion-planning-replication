```python
import pytest
import requests
import uuid
import time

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


def get_articles_by_author(author_username, token=None):
    """Get articles filtered by author."""
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    
    response = requests.get(
        f"{BASE_URL}/articles",
        params={"author": author_username},
        headers=headers
    )
    assert response.status_code == 200, f"Get articles by author failed: {response.text}"
    return response.json()


def test_article_filtering_by_author():
    """
    Verify that article filtering by author works correctly.
    
    Steps:
    1. Register two users (author1 and author2)
    2. Create articles for both authors
    3. Filter articles by author1's username - should only return author1's articles
    4. Filter articles by author2's username - should only return author2's articles
    5. Verify that articles from other authors are not included
    """
    # Generate unique usernames and emails
    author1_username = generate_unique_username()
    author2_username = generate_unique_username()
    author1_email = generate_unique_email()
    author2_email = generate_unique_email()
    
    # Register both users
    token1 = register_user(author1_username, author1_email)
    token2 = register_user(author2_username, author2_email)
    
    # Create articles for author1
    article1_title = f"Article 1 by {author1_username}"
    article1 = create_article(
        token1,
        title=article1_title,
        description="First article by author1",
        body="This is the body of the first article by author1.",
        tag_list=["test", "filtering"]
    )
    
    article2_title = f"Article 2 by {author1_username}"
    article2 = create_article(
        token1,
        title=article2_title,
        description="Second article by author1",
        body="This is the body of the second article by author1.",
        tag_list=["test", "filtering"]
    )
    
    # Create an article for author2
    article3_title = f"Article by {author2_username}"
    article3 = create_article(
        token2,
        title=article3_title,
        description="Article by author2",
        body="This is the body of an article by author2.",
        tag_list=["test", "other"]
    )
    
    # Test filtering by author1
    result1 = get_articles_by_author(author1_username, token1)
    
    # Verify response structure
    assert "articles" in result1, "Response should contain 'articles' key"
    assert "articlesCount" in result1, "Response should contain 'articlesCount' key"
    
    articles1 = result1["articles"]
    count1 = result1["articlesCount"]
    
    # Verify that we get exactly 2 articles from author1
    assert count1 == 2, f"Expected 2 articles from {author1_username}, got {count1}"
    assert len(articles1) == 2, f"Expected 2 articles in list, got {len(articles1)}"
    
    # Verify all returned articles are from author1
    for article in articles1:
        assert "author" in article, "Each article should have an 'author' field"
        assert article["author"]["username"] == author1_username, \
            f"Expected author '{author1_username}', got '{article['author']['username']}'"
    
    # Verify that the specific articles we created are in the results
    slugs1 = [a["slug"] for a in articles1]
    assert article1["slug"] in slugs1, f"Article 1 slug '{article1['slug']}' not found in results"
    assert article2["slug"] in slugs1, f"Article 2 slug '{article2['slug']}' not found in results"
    
    # Verify that author2's article is NOT in the results
    assert article3["slug"] not in slugs1, \
        f"Article from author2 '{article3['slug']}' should not be in author1's results"
    
    # Test filtering by author2
    result2 = get_articles_by_author(author2_username, token2)
    
    articles2 = result2["articles"]
    count2 = result2["articlesCount"]
    
    # Verify that we get exactly 1 article from author2
    assert count2 == 1, f"Expected 1 article from {author2_username}, got {count2}"
    assert len(articles2) == 1, f"Expected 1 article in list, got {len(articles2)}"
    
    # Verify the returned article is from author2
    assert articles2[0]["author"]["username"] == author2_username, \
        f"Expected author '{author2_username}', got '{articles2[0]['author']['username']}'"
    assert articles2[0]["slug"] == article3["slug"], \
        f"Expected slug '{article3['slug']}', got '{
