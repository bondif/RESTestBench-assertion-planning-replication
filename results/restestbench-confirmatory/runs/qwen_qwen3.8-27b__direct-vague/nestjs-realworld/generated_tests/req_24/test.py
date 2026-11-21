import requests
import pytest
import time
import uuid


BASE_URL = "http://localhost:3000/api"


def register_user():
    """Register a new user and return the token."""
    username = f"testuser_{uuid.uuid4().hex[:8]}"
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


def get_articles(token=None, limit=20, offset=0):
    """Get articles globally."""
    headers = {}
    if token:
        headers["Authorization"] = f"Token {token}"
    
    params = {
        "limit": limit,
        "offset": offset
    }
    
    response = requests.get(
        f"{BASE_URL}/articles",
        headers=headers,
        params=params
    )
    assert response.status_code == 200, f"Get articles failed: {response.text}"
    return response.json()


def test_articles_returned_in_descending_order_by_created_date():
    """
    Verify that articles are returned in descending order by created date.
    
    This test:
    1. Registers a new user
    2. Creates multiple articles with known creation times
    3. Retrieves the articles
    4. Verifies they are sorted in descending order by 'created' field
    """
    # Register a new user
    token = register_user()
    
    # Create multiple articles with distinct titles to track them
    num_articles = 5
    article_titles = []
    
    for i in range(num_articles):
        title = f"Test Article {i} - {uuid.uuid4().hex[:6]}"
        article_titles.append(title)
        
        # Create article
        article = create_article(
            token,
            title=title,
            description=f"Description for article {i}",
            body=f"Body content for article {i}",
            tag_list=["test"]
        )
        
        # Wait a bit to ensure different timestamps
        time.sleep(0.1)
    
    # Get all articles (with a high limit to ensure we get our articles)
    data = get_articles(token=token, limit=100, offset=0)
    
    assert "articles" in data
    assert "articlesCount" in data
    
    articles = data["articles"]
    
    # Filter to only our test articles
    our_articles = [a for a in articles if a["title"] in article_titles]
    
    # We should have all our articles
    assert len(our_articles) == num_articles, f"Expected {num_articles} articles, got {len(our_articles)}"
    
    # Verify that articles are in descending order by created date
    # The most recently created article should be first
    for i in range(len(our_articles) - 1):
        current_created = our_articles[i]["created"]
        next_created = our_articles[i + 1]["created"]
        
        # Parse ISO format dates for comparison
        from datetime import datetime
        current_dt = datetime.fromisoformat(current_created.replace('Z', '+00:00'))
        next_dt = datetime.fromisoformat(next_created.replace('Z', '+00:00'))
        
        assert current_dt >= next_dt, (
            f"Articles not in descending order by created date. "
            f"Article at index {i} (created: {current_created}) should be >= "
            f"article at index {i+1} (created: {next_created})"
        )
    
    # Additionally, verify that the first article in our list is the most recently created
    # (i.e., the last one we created)
    # Since we created articles in order 0, 1, 2, 3, 4, the most recent is article 4
    # So our_articles[0] should be the last created article
    # Let's verify by checking that the created dates are strictly decreasing or non-increasing
    created_dates = [a["created"] for a in our_articles]
    
    # Check that the list is sorted in descending order
    from datetime import datetime
    parsed_dates = [datetime.fromisoformat(d.replace('Z', '+00:00')) for d in created_dates]
    
    for i in range(len(parsed_dates) - 1):
        assert parsed_dates[i] >= parsed_dates[i + 1], (
            f"Created dates not in descending order: {created_dates}"
        )
