import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_taglist_handling():
    # Create user
    user_payload = {
        "user": {
            "username": "taglistuser1",
            "email": "taglistuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201
    data = resp.json()
    assert "user" in data
    assert "token" in data["user"]
    token = data["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create first article with tags
    article1_payload = {
        "article": {
            "title": "Multi Tag Article",
            "description": "Test article with multiple tags",
            "body": "This is a test article body.",
            "tagList": ["tag1", "tag2", "tag3"]
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article1_payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()
    assert "slug" in data
    slug1 = data["slug"]

    # GET first article
    resp = requests.get(f"{BASE_URL}/articles/{slug1}")
    assert resp.status_code == 200
    data = resp.json()
    assert "article" in data
    article = data["article"]
    assert "tagList" in article
    assert isinstance(article["tagList"], list)
    assert article["tagList"] == ["tag1", "tag2", "tag3"]

    # Create second article with empty tagList
    article2_payload = {
        "article": {
            "title": "Empty Tag Article",
            "description": "Test article with no tags",
            "body": "This is another test article body.",
            "tagList": []
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article2_payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()
    assert "slug" in data
    slug2 = data["slug"]

    # GET second article
    resp = requests.get(f"{BASE_URL}/articles/{slug2}")
    assert resp.status_code == 200
    data = resp.json()
    assert "article" in data
    article = data["article"]
    assert "tagList" in article
    assert isinstance(article["tagList"], list)
    assert article["tagList"] == []
