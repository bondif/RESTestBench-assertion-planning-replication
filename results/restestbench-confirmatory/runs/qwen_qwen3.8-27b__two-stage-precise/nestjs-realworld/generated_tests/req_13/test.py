import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_articles_by_author_filtering():
    # Create user1
    resp1 = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "author1",
                "email": "author1@test.com",
                "password": "pass123"
            }
        }
    )
    assert resp1.status_code == 201
    token1 = resp1.json()["user"]["token"]

    # Create user2
    resp2 = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "author2",
                "email": "author2@test.com",
                "password": "pass123"
            }
        }
    )
    assert resp2.status_code == 201
    token2 = resp2.json()["user"]["token"]

    # User1 creates article
    resp_art1 = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token1}"},
        json={
            "article": {
                "title": "Article By Author1",
                "description": "Description for Article By Author1",
                "body": "Body for Article By Author1"
            }
        }
    )
    assert resp_art1.status_code == 201

    # User2 creates article
    resp_art2 = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token2}"},
        json={
            "article": {
                "title": "Article By Author2",
                "description": "Description for Article By Author2",
                "body": "Body for Article By Author2"
            }
        }
    )
    assert resp_art2.status_code == 201

    # GET /api/articles?author=author1
    resp_filter1 = requests.get(
        f"{BASE_URL}/articles",
        params={"author": "author1"}
    )
    assert resp_filter1.status_code == 200
    data1 = resp_filter1.json()
    assert data1["articlesCount"] == 1
    articles1 = data1["articles"]
    assert len(articles1) == 1
    assert articles1[0]["title"] == "Article By Author1"

    # GET /api/articles?author=author2
    resp_filter2 = requests.get(
        f"{BASE_URL}/articles",
        params={"author": "author2"}
    )
    assert resp_filter2.status_code == 200
    data2 = resp_filter2.json()
    assert data2["articlesCount"] == 1
    articles2 = data2["articles"]
    assert len(articles2) == 1
    assert articles2[0]["title"] == "Article By Author2"

    # GET /api/articles (no filter)
    resp_all = requests.get(f"{BASE_URL}/articles")
    assert resp_all.status_code == 200
    data_all = resp_all.json()
    assert data_all["articlesCount"] == 2
