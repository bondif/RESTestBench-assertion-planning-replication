import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_create_user_and_article_and_retrieve():
    # Step 1: Create a user
    user_payload = {
        "user": {
            "username": "author1",
            "email": "author1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201
    data = resp.json()
    assert "user" in data
    user_obj = data["user"]
    assert "token" in user_obj
    token = user_obj["token"]

    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "My Test Article",
            "description": "Test description",
            "body": "Article body content",
            "tagList": ["testing", "nestjs"]
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201
    data = resp.json()
    # The response is unwrapped article object based on UnwrappedArticleResponse
    article_obj = data
    assert "title" in article_obj
    assert article_obj["title"] == "My Test Article"
    assert article_obj["description"] == "Test description"
    assert "tagList" in article_obj
    assert "testing" in article_obj["tagList"]
    assert "nestjs" in article_obj["tagList"]
    assert "slug" in article_obj
    slug = article_obj["slug"]
    assert slug.startswith("my-test-article-")

    # Step 3: Retrieve the article
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200
    data = resp.json()
    assert "article" in data
    article_obj = data["article"]
    assert article_obj["title"] == "My Test Article"
