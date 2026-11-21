```python
import pytest
import requests
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def register_user(username, email, password):
    """Register a new user and return the token."""
    url = f"{BASE_URL}/users"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    response = requests.post(url, json=payload)
    assert response.status_code == 201, f"User registration failed with status {response.status_code}: {response.text}"
    data = response.json()
    assert "user" in data, "Response does not contain 'user' key"
    user = data["user"]
    assert "token" in user, "User response does not contain 'token'"
    return user["token"]


def create_article(token, title, description="Test description", body="Test body"):
    """Create an article with the given token and return the article data."""
    url = f"{BASE_URL}/articles"
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body
        }
    }
    headers = {
        "Authorization": f"Token {token}"
    }
    response = requests.post(url, json=payload, headers=headers)
    assert response.status_code == 201, f"Article creation failed with status {response.status_code}: {response.text}"
    return response.json()


def get_articles(author=None):
    """Get articles, optionally filtered by author."""
    url = f"{BASE_URL}/articles"
    params = {}
    if author:
        params["author"] = author
    response = requests.get(url, params=params)
    assert response.status_code == 200, f"Get articles failed with status {response.status_code}: {response.text}"
    return response.json()


def test_article_author_filtering():
    """
    Test that articles can be filtered by author correctly.
    
    Scenario:
    1. Create user1 (author1) and user2 (author2)
    2. User1 creates article 'Article By Author1'
    3. User2 creates article 'Article By Author2'
    4. GET /api/articles?author=author1 -> should return only 'Article By Author1'
    5. GET /api/articles?author=author2 -> should return only 'Article By Author2'
    6. GET /api/articles (no filter) -> should return both articles
    """
    # Generate unique usernames to avoid conflicts with existing data
    unique_suffix = str(uuid.uuid4())[:8]
    username1 = f"author1_{unique_suffix}"
    username2 = f"author2_{unique_suffix}"
    email1 = f"author1_{unique_suffix}@test.com"
    email2 = f"author2_{unique_suffix}@test.com"
    password = "pass123"
    
    # Step 1: Create user1 and user2
    token1 = register_user(username1, email1, password)
    token2 = register_user(username2, email2, password)
    
    # Step 2: User1 creates article 'Article By Author1'
    article1_title = "Article By Author1"
    article1 = create_article(token1, article1_title)
    assert article1["title"] == article1_title
    assert article1["author"]["username"] == username1
    
    # Step 3: User2 creates article 'Article By Author2'
    article2_title = "Article By Author2"
    article2 = create_article(token2, article2_title)
    assert article2["title"] == article2_title
    assert article2["author"]["username"] == username2
    
    # Step 4: GET /api/articles?author=author1
    # Verify articlesCount is 1 and articles array contains only 'Article By Author1'
    result1 = get_articles(author=username1)
    assert "articles" in result1, "Response does not contain 'articles' key"
    assert "articlesCount" in result1, "Response does not contain 'articlesCount' key"
    assert result1["articlesCount"] == 1, f"Expected articlesCount to be 1, got {result1['articlesCount']}"
    assert len(result1["articles"]) == 1, f"Expected 1 article, got {len(result1['articles'])}"
    assert result1["articles"][0]["title"] == article1_title, \
        f"Expected article title '{article1_title}', got '{result1['articles'][0]['title']}'"
    assert result1["articles"][0]["author"]["username"] == username1, \
        f"Expected author '{username1}', got '{result1['articles'][0]['author']['username']}'"
    
    # Step 5: GET /api/articles?author=author2
    # Verify articlesCount is 1 and articles array contains only 'Article By Author2'
    result2 = get_articles(author=username2)
    assert "articles" in result2, "Response does not contain 'articles' key"
    assert "articlesCount" in result2, "Response does not contain 'articlesCount' key"
    assert result2["articlesCount"] == 1, f"Expected articlesCount to be 1, got {result2['articlesCount']}"
    assert len(result2["articles"]) == 1, f"Expected 1 article, got {len(result2['articles'])}"
    assert result2["articles"][0]["title"] == article2_title, \
        f"Expected article title '{article2_title}', got '{result2['articles'][0]['title']}'"
    assert result2["articles"][0]["author"]["username"] == username2, \
        f"Expected author '{username2}', got '{result2['articles'][0]['author']['username']}'"
    
    # Step 6: GET /api/articles (no filter)
    # Verify articlesCount is 2
    result_all = get_articles()
    assert "articles" in result_all, "Response does not contain 'articles' key"
    assert "articlesCount" in result_all, "Response does not contain 'articlesCount' key"
    assert result_all["articlesCount"] == 2, f"Expected articlesCount to be 2, got {result_all['articlesCount']}"
    assert len(result_all["articles"]) == 2, f"Expected 2 articles, got {len(result_all['articles'])}"
    
    # Verify both articles are present in the unfiltered result
    titles = [article["title"] for article in result_all["articles"]]
