```python
import pytest
import requests
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def test_feed_pagination():
    # Generate unique suffix to avoid conflicts with existing users
    suffix = str(uuid.uuid4())[:8]
    
    user1_username = f"feedpageuser1_{suffix}"
    user1_email = f"feedpageuser1_{suffix}@test.com"
    user1_password = "pass123"
    
    user2_username = f"feedpageauthor1_{suffix}"
    user2_email = f"feedpageauthor1_{suffix}@test.com"
    user2_password = "pass123"
    
    # Step 1: Create user1
    response = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": user1_username,
                "email": user1_email,
                "password": user1_password
            }
        }
    )
    assert response.status_code == 201, f"Failed to create user1: {response.text}"
    user1_data = response.json()["user"]
    user1_token = user1_data["token"]
    assert user1_data["username"] == user1_username
    assert user1_data["email"] == user1_email
    
    # Step 2: Create user2
    response = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": user2_username,
                "email": user2_email,
                "password": user2_password
            }
        }
    )
    assert response.status_code == 201, f"Failed to create user2: {response.text}"
    user2_data = response.json()["user"]
    user2_token = user2_data["token"]
    assert user2_data["username"] == user2_username
    assert user2_data["email"] == user2_email
    
    # Step 3: User1 follows user2
    headers_user1 = {"Authorization": f"Token {user1_token}"}
    response = requests.post(
        f"{BASE_URL}/profiles/{user2_username}/follow",
        headers=headers_user1
    )
    assert response.status_code in [200, 201], f"Failed to follow user2: {response.text}"
    profile_data = response.json()["profile"]
    assert profile_data["username"] == user2_username
    assert profile_data["following"] is True
    
    # Step 4: User2 creates 5 articles
    headers_user2 = {"Authorization": f"Token {user2_token}"}
    article_titles = [f"Article {i}_{suffix}" for i in range(1, 6)]
    created_articles = []
    
    for i, title in enumerate(article_titles):
        response = requests.post(
            f"{BASE_URL}/articles",
            headers=headers_user2,
            json={
                "article": {
                    "title": title,
                    "description": f"Description for {title}",
                    "body": f"Body for {title}"
                }
            }
        )
        assert response.status_code == 201, f"Failed to create article {title}: {response.text}"
        article = response.json()
        assert article["title"] == title
        assert article["slug"] is not None
        created_articles.append(article)
        
        # Small delay to ensure different timestamps for ordering
        time.sleep(0.1)
    
    # Step 5: User1 GETs /api/articles/feed?limit=2
    response = requests.get(
        f"{BASE_URL}/articles/feed",
        headers=headers_user1,
        params={"limit": 2}
    )
    assert response.status_code == 200, f"Failed to get feed: {response.text}"
    feed_data = response.json()
    
    # Verify articlesCount is 5 (total)
    assert "articlesCount" in feed_data, "articlesCount missing from response"
    assert feed_data["articlesCount"] == 5, f"Expected articlesCount to be 5, got {feed_data['articlesCount']}"
    
    # Verify only 2 articles returned
    assert "articles" in feed_data, "articles missing from response"
    assert isinstance(feed_data["articles"], list), "articles should be a list"
    assert len(feed_data["articles"]) == 2, f"Expected 2 articles, got {len(feed_data['articles'])}"
    
    # Store the slugs of the first page
    first_page_slugs = [article["slug"] for article in feed_data["articles"]]
    first_page_titles = [article["title"] for article in feed_data["articles"]]
    
    # Verify all articles are from user2
    for article in feed_data["articles"]:
        assert article["author"]["username"] == user2_username, f"Article author should be {user2_username}"
    
    # Step 6: User1 GETs /api/articles/feed?limit=2&offset=2
    response = requests.get(
        f"{BASE_URL}/articles/feed",
        headers=headers_user1,
        params={"limit": 2, "offset": 2}
    )
    assert response.status_code == 200, f"Failed to get feed with offset: {response.text}"
    feed_data_page2 = response.json()
    
    # Verify articlesCount is still 5 (total)
    assert "articlesCount" in feed_data_page2, "articlesCount missing from response"
    assert feed_data_page2["articlesCount"] == 5, f"Expected articlesCount to be 5, got {feed_data_page2['articlesCount']}"
    
    # Verify only 2 articles returned
    assert "articles" in feed_data_page2, "articles missing from response"
    assert isinstance(feed_data_page2["articles"], list), "articles should be a list"
    assert len(feed_data_page2["articles"]) == 2, f"Expected 2 articles, got {len(feed_data_page2['articles'])}"
    
    # Store the slugs of the second page
    second_page_slugs = [article["slug"] for article in feed_data_page2["articles"]]
    second_page_titles = [article["title"] for article in feed_data_page2["articles"]]
    
    # Verify all articles are from user2
    for article in feed_data_page2["articles"]:
        assert article["author"]["username"] == user2_username, f"Article author should be {user2_username}"
    
    # Verify that the two pages contain different articles
    assert set(first_page_slugs).isdisjoint(set(second_page_slugs)), \
        f"Pages should contain
