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
    assert resp1.status_code == 201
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
    assert resp2.status_code == 201
    token2 = resp2.json()["user"]["token"]

    # User1 creates article
    article1_payload = {
        "article": {
            "title": "User1 Article",
            "description": "desc",
            "body": "body"
        }
    }
    headers1 = {"Authorization": f"Token {token1}"}
    resp_article1 = requests.post(f"{BASE_URL}/articles", json=article1_payload, headers=headers1)
    assert resp_article1.status_code == 201

    # User2 creates article
    article2_payload = {
        "article": {
            "title": "User2 Article",
            "description": "desc",
            "body": "body"
        }
    }
    headers2 = {"Authorization": f"Token {token2}"}
    resp_article2 = requests.post(f"{BASE_URL}/articles", json=article2_payload, headers=headers2)
    assert resp_article2.status_code == 201

    # GET articles for author1
    resp_get1 = requests.get(f"{BASE_URL}/articles", params={"author": "articleauthor1"})
    assert resp_get1.status_code == 200
    data1 = resp_get1.json()
    assert data1["articlesCount"] == 1
    assert len(data1["articles"]) == 1
    assert data1["articles"][0]["title"] == "User1 Article"

    # GET articles for author2
    resp_get2 = requests.get(f"{BASE_URL}/articles", params={"author": "articleauthor2"})
    assert resp_get2.status_code == 200
    data2 = resp_get2.json()
    assert data2["articlesCount"] == 1
    assert len(data2["articles"]) == 1
    assert data2["articles"][0]["title"] == "User2 Article"
