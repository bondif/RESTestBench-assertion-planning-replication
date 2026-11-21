import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_empty_feed_returns_empty_result():
    """
    Test that when a user follows nobody, GET /api/articles/feed returns
    articlesCount of 0 and an empty articles array.
    """
    # Step 1: Create user1 (the one who will check the feed)
    user1_data = {
        "user": {
            "username": "emptyfeeduser1",
            "email": "emptyfeeduser1@test.com",
            "password": "pass123"
        }
    }
    resp1 = requests.post(f"{BASE_URL}/users", json=user1_data)
    assert resp1.status_code == 201, f"Failed to create user1: {resp1.text}"
    user1_token = resp1.json()["user"]["token"]

    # Step 2: Create user2 (the author who will create an article)
    user2_data = {
        "user": {
            "username": "emptyfeedauthor1",
            "email": "emptyfeedauthor1@test.com",
            "password": "pass123"
        }
    }
    resp2 = requests.post(f"{BASE_URL}/users", json=user2_data)
    assert resp2.status_code == 201, f"Failed to create user2: {resp2.text}"
    user2_token = resp2.json()["user"]["token"]

    # Step 3: User2 creates an article
    article_data = {
        "article": {
            "title": "Article by User2",
            "description": "A test article",
            "body": "This is the body of the article."
        }
    }
    headers2 = {"Authorization": f"Token {user2_token}"}
    resp_article = requests.post(f"{BASE_URL}/articles", json=article_data, headers=headers2)
    assert resp_article.status_code == 201, f"Failed to create article: {resp_article.text}"

    # Step 4: User1 (who follows nobody) GETs /api/articles/feed
    headers1 = {"Authorization": f"Token {user1_token}"}
    resp_feed = requests.get(f"{BASE_URL}/articles/feed", headers=headers1)
    assert resp_feed.status_code == 200, f"Feed request failed: {resp_feed.text}"

    feed_data = resp_feed.json()

    # Verify articlesCount is 0
    assert "articlesCount" in feed_data, "articlesCount not found in response"
    assert feed_data["articlesCount"] == 0, f"Expected articlesCount to be 0, got {feed_data['articlesCount']}"

    # Verify articles array is empty
    assert "articles" in feed_data, "articles not found in response"
    assert isinstance(feed_data["articles"], list), "articles should be a list"
    assert len(feed_data["articles"]) == 0, f"Expected articles array to be empty, got {len(feed_data['articles'])} items"
