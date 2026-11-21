import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_taglist_handling():
    # Create a user
    user_payload = {
        "user": {
            "username": "taglistuser1",
            "email": "taglistuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"User creation failed: {resp.text}"
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create an article with tagList ['tag1', 'tag2', 'tag3']
    article_payload = {
        "article": {
            "title": "Multi Tag Article",
            "description": "Test article with multiple tags",
            "body": "Test body",
            "tagList": ["tag1", "tag2", "tag3"]
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    slug = resp.json()["slug"]

    # GET the article and verify tagList
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"GET article failed: {resp.text}"
    article = resp.json()["article"]
    assert article["tagList"] == ["tag1", "tag2", "tag3"], f"Expected tagList ['tag1', 'tag2', 'tag3'], got {article['tagList']}"

    # Create another article with empty tagList
    article_payload2 = {
        "article": {
            "title": "Empty Tag Article",
            "description": "Test article with no tags",
            "body": "Test body",
            "tagList": []
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload2, headers=headers)
    assert resp.status_code == 201, f"Second article creation failed: {resp.text}"
    slug2 = resp.json()["slug"]

    # GET the second article and verify tagList is empty
    resp = requests.get(f"{BASE_URL}/articles/{slug2}")
    assert resp.status_code == 200, f"GET second article failed: {resp.text}"
    article2 = resp.json()["article"]
    assert article2["tagList"] == [], f"Expected empty tagList [], got {article2['tagList']}"
