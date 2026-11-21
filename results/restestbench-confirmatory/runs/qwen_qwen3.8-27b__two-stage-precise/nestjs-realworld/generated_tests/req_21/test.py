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
    slug = resp.json()["slug"]

    # Step 3: GET /api/articles/{slug}
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Article retrieval failed: {resp.text}"
    article = resp.json()["article"]

    # Assertions based on planned_assertions
    assert article["title"] == "Test Article Title", "Article title does not match expected value"
    assert article["description"] == "Test article description content", "Article description does not match expected value"
