import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_feed_after_follow():
    # Create user1
    resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "feeduser1",
                "email": "feeduser1@test.com",
                "password": "pass123"
            }
        }
    )
    assert resp.status_code == 201
    user1_token = resp.json()["user"]["token"]

    # Create user2
    resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "feedauthor1",
                "email": "feedauthor1@test.com",
                "password": "pass123"
            }
        }
    )
    assert resp.status_code == 201
    user2_token = resp.json()["user"]["token"]

    # Create user3
    resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "feedauthor2",
                "email": "feedauthor2@test.com",
                "password": "pass123"
            }
        }
    )
    assert resp.status_code == 201
    user3_token = resp.json()["user"]["token"]

    # User2 creates article 'Article By Followed'
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {user2_token}"},
        json={
            "article": {
                "title": "Article By Followed",
                "description": "desc",
                "body": "body"
            }
        }
    )
    assert resp.status_code == 201

    # User3 creates article 'Article By Not Followed'
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {user3_token}"},
        json={
            "article": {
                "title": "Article By Not Followed",
                "description": "desc",
                "body": "body"
            }
        }
    )
    assert resp.status_code == 201

    # Using user1's token, GET /api/articles/feed
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {user1_token}"}
    )
    assert resp.status_code == 200
    feed_data = resp.json()
    assert feed_data["articlesCount"] == 0

    # User1 follows user2
    resp = requests.post(
        f"{BASE_URL}/profiles/feedauthor1/follow",
        headers={"Authorization": f"Token {user1_token}"}
    )
    assert resp.status_code in [200, 201]

    # GET /api/articles/feed again
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {user1_token}"}
    )
    assert resp.status_code == 200
    feed_data = resp.json()
    assert feed_data["articlesCount"] == 1

    titles = [article["title"] for article in feed_data["articles"]]
    assert "Article By Followed" in titles
    assert "Article By Not Followed" not in titles
