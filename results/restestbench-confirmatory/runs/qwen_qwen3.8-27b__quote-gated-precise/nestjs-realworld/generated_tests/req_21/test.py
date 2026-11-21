import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_article_title_and_description_persistence():
    # Step 1: Create user1
    user_payload = {
        "user": {
            "username": "fieldsuser1",
            "email": "fieldsuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"User creation failed: {resp.text}"
    token = resp.json()["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "Test Article Title",
            "description": "Test article description content",
            "body": "Test article body content"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    article_data = resp.json()
    slug = article_data["slug"]
    assert slug, "Slug was not returned in article creation response"

    # Step 3: GET /api/articles/{slug}
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"GET article failed: {resp.text}"
    article = resp.json()["article"]

    # Planned assertions
    assert article["title"] == "Test Article Title", f"Title mismatch: {article['title']}"
    assert article["description"] == "Test article description content", f"Description mismatch: {article['description']}"
