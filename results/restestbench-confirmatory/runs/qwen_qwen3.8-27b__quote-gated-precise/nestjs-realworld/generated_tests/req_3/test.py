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
    assert resp.status_code == 201, f"Expected 201 for user creation, got {resp.status_code}"
    
    # Extract token for authentication
    user_data = resp.json()
    token = user_data["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "My Test Article",
            "description": "Test description",
            "body": "Article body content",
            "tagList": ["testing", "nestjs"]
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert resp.status_code == 201, f"Expected 201 for article creation, got {resp.status_code}"
    
    # Extract article data
    article_data = resp.json()
    
    # Verify article fields
    assert article_data["title"] == "My Test Article", f"Expected title 'My Test Article', got {article_data['title']}"
    assert article_data["description"] == "Test description", f"Expected description 'Test description', got {article_data['description']}"
    assert "testing" in article_data["tagList"], f"Expected 'testing' in tagList, got {article_data['tagList']}"
    assert "nestjs" in article_data["tagList"], f"Expected 'nestjs' in tagList, got {article_data['tagList']}"
    
    slug = article_data["slug"]
    assert slug.startswith("my-test-article-"), f"Expected slug to start with 'my-test-article-', got {slug}"

    # Step 3: Retrieve the article via GET /api/articles/{slug}
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Expected 200 for article retrieval, got {resp.status_code}"
    
    # Verify retrieved article title
    retrieved_article = resp.json()["article"]
    assert retrieved_article["title"] == "My Test Article", f"Expected title 'My Test Article', got {retrieved_article['title']}"
