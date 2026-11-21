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


def create_article(token, title, description, body):
    """Create an article using the given token."""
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


def follow_user(token, username):
    """Follow a user using the given token."""
    url = f"{BASE_URL}/profiles/{username}/follow"
    headers = {
        "Authorization": f"Token {token}"
    }
    response = requests.post(url, headers=headers)
    assert response.status_code in [200, 201], f"Follow user failed with status {response.status_code}: {response.text}"
    return response.json()


def get_feed(token):
    """Get the feed for a user using the given token."""
    url = f"{BASE_URL}/articles/feed"
    headers = {
        "Authorization": f"Token {token}"
    }
    response = requests.get(url, headers=headers)
    assert response.status_code == 200, f"Get feed failed with status {response.status_code}: {response.text}"
    return response.json()


def test_feed_following_behavior():
    """
    Test that the feed only shows articles from followed users.
    
    Steps:
    1. Create user1 (feeduser1), user2 (feedauthor1), user3 (feedauthor2)
    2. User2 creates article 'Article By Followed'
    3. User3 creates article 'Article By Not Followed'
    4. Using user1's token, GET /api/articles/feed - verify articlesCount is 0
    5. User1 follows user2
    6. GET /api/articles/feed again - verify articlesCount is 1
    7. Verify articles array contains 'Article By Followed' and does NOT contain 'Article By Not Followed'
    """
    # Generate unique suffixes to avoid conflicts with existing users
    suffix = str(uuid.uuid4())[:8]
    
    user1_username = f"feeduser1_{suffix}"
    user1_email = f"feeduser1_{suffix}@test.com"
    user1_password = "pass123"
    
    user2_username = f"feedauthor1_{suffix}"
    user2_email = f"feedauthor1_{suffix}@test.com"
    user2_password = "pass123"
    
    user3_username = f"feedauthor2_{suffix}"
    user3_email = f"feedauthor2_{suffix}@test.com"
    user3_password = "pass123"
    
    # Step 1: Create users
    token1 = register_user(user1_username, user1_email, user1_password)
    token2 = register_user(user2_username, user2_email, user2_password)
    token3 = register_user(user3_username, user3_email, user3_password)
    
    # Step 2: User2 creates article 'Article By Followed'
    article1 = create_article(
        token2,
        "Article By Followed",
        "This article is by a followed user",
        "Body of article by followed user"
    )
    assert "slug" in article1, "Created article does not have a slug"
    
    # Step 3: User3 creates article 'Article By Not Followed'
    article2 = create_article(
        token3,
        "Article By Not Followed",
        "This article is by a not followed user",
        "Body of article by not followed user"
    )
    assert "slug" in article2, "Created article does not have a slug"
    
    # Step 4: Using user1's token, GET /api/articles/feed - verify articlesCount is 0
    feed_response = get_feed(token1)
    assert "articles" in feed_response, "Feed response does not contain 'articles'"
    assert "articlesCount" in feed_response, "Feed response does not contain 'articlesCount'"
    assert feed_response["articlesCount"] == 0, f"Expected articlesCount to be 0, got {feed_response['articlesCount']}"
    assert len(feed_response["articles"]) == 0, f"Expected articles array to be empty, got {len(feed_response['articles'])} articles"
    
    # Step 5: User1 follows user2
    follow_response = follow_user(token1, user2_username)
    assert "profile" in follow_response, "Follow response does not contain 'profile'"
    profile = follow_response["profile"]
    assert profile["username"] == user2_username, f"Expected profile username to be {user2_username}, got {profile['username']}"
    assert profile["following"] == True, f"Expected following to be True, got {profile['following']}"
    
    # Step 6: GET /api/articles/feed again - verify articlesCount is 1
    feed_response2 = get_feed(token1)
    assert "articles" in feed_response2, "Feed response does not contain 'articles'"
    assert "articlesCount" in feed_response2, "Feed response does not contain 'articlesCount'"
    assert feed_response2["articlesCount"] == 1, f"Expected articlesCount to be 1, got {feed_response2['articlesCount']}"
    assert len(feed_response2["articles"]) == 1, f"Expected 1 article in feed, got {len(feed_response2['articles'])}"
    
    # Step 7: Verify articles array contains
