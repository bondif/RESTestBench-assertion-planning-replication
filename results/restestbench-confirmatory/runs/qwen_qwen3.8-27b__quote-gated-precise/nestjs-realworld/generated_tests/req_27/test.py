import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_empty_feed_for_user_with_no_follows():
    # Create user1
    user1_payload = {
        "user": {
            "username": "emptyfeeduser1",
            "email": "emptyfeeduser1@test.com",
            "password": "pass123"
        }
    }
    resp1 = requests.post(f"{BASE_URL}/users", json=user1_payload)
    assert resp1.status_code == 201, f"Failed to create user1: {resp1.text}"
    user1_token = resp1.json()["user"]["token"]

    # Create user2
    user2_payload = {
        "user": {
            "username": "emptyfeedauthor1",
            "email": "emptyfeedauthor1@test.com",
            "password": "pass123"
        }
    }
    resp2 = requests.post(f"{BASE_URL}/users", json=user2_payload)
    assert resp2.status_code == 201, f"Failed to create user2: {resp2.text}"
    user2_token = resp2.json()["user"]["token"]

    # User2 creates an article
    article_payload = {
        "article": {
            "title": "Article by User2",
            "description": "A test article",
            "body": "This is a test article body."
        }
    }
    resp_article = requests.post(
        f"{BASE_URL}/articles",
        json=article_payload,
        headers={"Authorization": f"Token {user2_token}"}
    )
    assert resp_article.status_code == 201, f"Failed to create article: {resp_article.text}"

    # User1 (who follows nobody) GETs /api/articles/feed
    headers_user1 = {"Authorization": f"Token {user1_token}"}
    resp_feed = requests.get(f"{BASE_URL}/articles/feed", headers=headers_user1)
    assert resp_feed.status_code == 200, f"Failed to get feed: {resp_feed.text}"

    feed_data = resp_feed.json()
    
    # Verify articlesCount is 0
    assert feed_data["articlesCount"] == 0, f"Expected articlesCount to be 0, got {feed_data['articlesCount']}"
    
    # Verify articles array is empty
    assert feed_data["articles"] == [], f"Expected articles array to be empty, got {feed_data['articles']}"
