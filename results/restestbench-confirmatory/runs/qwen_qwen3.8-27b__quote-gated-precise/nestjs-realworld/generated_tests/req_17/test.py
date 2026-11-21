import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_author_article_relationship():
    # Create user1
    user1_payload = {
        "user": {
            "username": "articleauthor1",
            "email": "articleauthor1@test.com",
            "password": "pass123"
        }
    }
    resp1 = requests.post(f"{BASE_URL}/users", json=user1_payload)
    assert resp1.status_code == 201, f"Failed to create user1: {resp1.text}"
    token1 = resp1.json()["user"]["token"]

    # Create user2
    user2_payload = {
        "user": {
            "username": "articleauthor2",
            "email": "articleauthor2@test.com",
            "password": "pass123"
        }
    }
    resp2 = requests.post(f"{BASE_URL}/users", json=user2_payload)
    assert resp2.status_code == 201, f"Failed to create user2: {resp2.text}"
    token2 = resp2.json()["user"]["token"]

    # User1 creates article 'User1 Article'
    article1_payload = {
        "article": {
            "title": "User1 Article",
            "description": "Description for User1 Article",
            "body": "Body for User1 Article"
        }
    }
    headers1 = {"Authorization": f"Token {token1}"}
    resp_article1 = requests.post(f"{BASE_URL}/articles", json=article1_payload, headers=headers1)
    assert resp_article1.status_code == 201, f"Failed to create article for user1: {resp_article1.text}"

    # User2 creates article 'User2 Article'
    article2_payload = {
        "article": {
            "title": "User2 Article",
            "description": "Description for User2 Article",
            "body": "Body for User2 Article"
        }
    }
    headers2 = {"Authorization": f"Token {token2}"}
    resp_article2 = requests.post(f"{BASE_URL}/articles", json=article2_payload, headers=headers2)
    assert resp_article2.status_code == 201, f"Failed to create article for user2: {resp_article2.text}"

    # GET /api/articles?author=articleauthor1
    resp_get1 = requests.get(f"{BASE_URL}/articles", params={"author": "articleauthor1"})
    assert resp_get1.status_code == 200, f"Failed to get articles for author1: {resp_get1.text}"
    data1 = resp_get1.json()
    
    # Verify articlesCount is 1
    assert data1["articlesCount"] == 1, f"Expected articlesCount to be 1 for author1, got {data1['articlesCount']}"
    
    # Verify contains only 'User1 Article'
    articles1 = data1["articles"]
    assert len(articles1) == 1, f"Expected 1 article for author1, got {len(articles1)}"
    assert articles1[0]["title"] == "User1 Article", f"Expected article title 'User1 Article', got '{articles1[0]['title']}'"

    # GET /api/articles?author=articleauthor2
    resp_get2 = requests.get(f"{BASE_URL}/articles", params={"author": "articleauthor2"})
    assert resp_get2.status_code == 200, f"Failed to get articles for author2: {resp_get2.text}"
    data2 = resp_get2.json()
    
    # Verify articlesCount is 1
    assert data2["articlesCount"] == 1, f"Expected articlesCount to be 1 for author2, got {data2['articlesCount']}"
    
    # Verify contains only 'User2 Article'
    articles2 = data2["articles"]
    assert len(articles2) == 1, f"Expected 1 article for author2, got {len(articles2)}"
    assert articles2[0]["title"] == "User2 Article", f"Expected article title 'User2 Article', got '{articles2[0]['title']}'"
