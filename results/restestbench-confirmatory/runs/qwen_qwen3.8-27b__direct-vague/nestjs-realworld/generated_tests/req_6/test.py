```python
import pytest
import requests
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def register_user(username, email, password):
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
    assert response.status_code == 201, f"Registration failed: {response.text}"
    return response.json()["user"]["token"]


def create_article(token, title, description, body, tag_list=None):
    """Create an article and return the article data."""
    article_data = {
        "article": {
            "title": title,
            "description": description,
            "body": body
        }
    }
    if tag_list:
        article_data["article"]["tagList"] = tag_list
    
    response = requests.post(
        f"{BASE_URL}/articles",
        json=article_data,
        headers={"Authorization": f"Token {token}"}
    )
    assert response.status_code == 201, f"Article creation failed: {response.text}"
    return response.json()


def follow_user(token, username):
    """Follow a user."""
    response = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"}
    )
    assert response.status_code in [200, 201], f"Follow failed: {response.text}"
    return response.json()


def unfollow_user(token, username):
    """Unfollow a user."""
    response = requests.delete(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"}
    )
    assert response.status_code == 200, f"Unfollow failed: {response.text}"
    return response.json()


def get_feed(token, limit=20, offset=0):
    """Get the article feed for a user."""
    response = requests.get(
        f"{BASE_URL}/articles/feed",
        params={"limit": limit, "offset": offset},
        headers={"Authorization": f"Token {token}"}
    )
    assert response.status_code == 200, f"Feed retrieval failed: {response.text}"
    return response.json()


def test_article_feed_only_returns_articles_from_followed_users():
    """
    Verify that the article feed only returns articles from users that the current user follows.
    
    Test scenario:
    1. Create three users: user_a (the one whose feed we check), user_b, and user_c
    2. user_a follows user_b but NOT user_c
    3. user_b creates an article
    4. user_c creates an article
    5. Verify that user_a's feed contains user_b's article but NOT user_c's article
    """
    # Generate unique identifiers to avoid conflicts
    unique_id = str(uuid.uuid4())[:8]
    
    # Create three users
    user_a_username = f"test_user_a_{unique_id}"
    user_a_email = f"test_user_a_{unique_id}@example.com"
    user_a_password = "password123"
    
    user_b_username = f"test_user_b_{unique_id}"
    user_b_email = f"test_user_b_{unique_id}@example.com"
    user_b_password = "password123"
    
    user_c_username = f"test_user_c_{unique_id}"
    user_c_email = f"test_user_c_{unique_id}@example.com"
    user_c_password = "password123"
    
    # Register all three users
    token_a = register_user(user_a_username, user_a_email, user_a_password)
    token_b = register_user(user_b_username, user_b_email, user_b_password)
    token_c = register_user(user_c_username, user_c_email, user_c_password)
    
    # user_a follows user_b
    follow_user(token_a, user_b_username)
    
    # user_a does NOT follow user_c
    
    # user_b creates an article
    article_b_title = f"Article from user_b_{unique_id}"
    article_b = create_article(
        token_b,
        title=article_b_title,
        description="This is an article from user_b",
        body="Body of article from user_b"
    )
    article_b_slug = article_b["slug"]
    
    # user_c creates an article
    article_c_title = f"Article from user_c_{unique_id}"
    article_c = create_article(
        token_c,
        title=article_c_title,
        description="This is an article from user_c",
        body="Body of article from user_c"
    )
    article_c_slug = article_c["slug"]
    
    # Wait a moment to ensure articles are indexed
    time.sleep(1)
    
    # Get user_a's feed
    feed_data = get_feed(token_a, limit=50, offset=0)
    
    # Verify the feed structure
    assert "articles" in feed_data, "Feed response should contain 'articles' key"
    assert "articlesCount" in feed_data, "Feed response should contain 'articlesCount' key"
    
    articles = feed_data["articles"]
    articles_count = feed_data["articlesCount"]
    
    # Verify that user_b's article IS in the feed
    article_b_in_feed = any(
        article["slug"] == article_b_slug for article in articles
    )
    assert article_b_in_feed, f"Article from followed user_b should be in user_a's feed. Feed articles: {[a['slug'] for a in articles]}"
    
    # Verify that user_c's article is NOT in the feed
    article_c_in_feed = any(
        article["slug"] == article_c_slug for article in articles
    )
    assert not article_c_in_feed, f"Article from non-followed user_c should NOT be in user_a's feed. Feed articles: {[a['slug'] for a in articles]}"
    
    # Verify that all articles in the feed are from followed users
    # In this test, only user_b is followed, so all articles should be from user_b
    for article in articles:
        author_username = article["author"]["username"]
        # The only followed user is user_b, so all articles should be from user_b
        # Note: There might be other articles from user_b if they created more, but in this test only one
        assert author_username == user_b_username, f"Article in feed is from {author_username}, but only {
