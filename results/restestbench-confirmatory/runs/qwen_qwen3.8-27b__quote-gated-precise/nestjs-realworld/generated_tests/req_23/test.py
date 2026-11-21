import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_feed_pagination():
    # Create user1
    resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "feedpageuser1",
                "email": "feedpageuser1@test.com",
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
                "username": "feedpageauthor1",
                "email": "feedpageauthor1@test.com",
                "password": "pass123"
            }
        }
    )
    assert resp.status_code == 201
    user2_token = resp.json()["user"]["token"]

    # User1 follows user2
    resp = requests.post(
        f"{BASE_URL}/profiles/feedpageauthor1/follow",
        headers={"Authorization": f"Token {user1_token}"}
    )
    assert resp.status_code in [200, 201]

    # User2 creates 5 articles
    for i in range(1, 6):
        resp = requests.post(
            f"{BASE_URL}/articles",
            headers={"Authorization": f"Token {user2_token}"},
            json={
                "article": {
                    "title": f"Article {i}",
                    "description": f"Description for Article {i}",
                    "body": f"Body for Article {i}"
                }
            }
        )
        assert resp.status_code == 201

    # User1 GETs /api/articles/feed?limit=2
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        params={"limit": 2},
        headers={"Authorization": f"Token {user1_token}"}
    )
    assert resp.status_code == 200
    data = resp.json()
    
    # Verify articlesCount is 5 (total)
    assert data["articlesCount"] == 5
    
    # Verify only 2 articles returned
    assert len(data["articles"]) == 2
    
    first_page_slugs = [article["slug"] for article in data["articles"]]

    # User1 GETs /api/articles/feed?limit=2&offset=2
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        params={"limit": 2, "offset": 2},
        headers={"Authorization": f"Token {user1_token}"}
    )
    assert resp.status_code == 200
    data2 = resp.json()
    
    # Verify 2 articles returned
    assert len(data2["articles"]) == 2
    
    second_page_slugs = [article["slug"] for article in data2["articles"]]
    
    # Verify 2 different articles returned (different from first page)
    assert set(first_page_slugs).isdisjoint(set(second_page_slugs))
