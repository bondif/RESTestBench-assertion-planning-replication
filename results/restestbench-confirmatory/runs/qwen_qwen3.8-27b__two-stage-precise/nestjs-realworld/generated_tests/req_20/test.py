import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_duplicate_title_article_slugs_are_unique():
    # Create user1
    user_payload = {
        "user": {
            "username": "sluguser1",
            "email": "sluguser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"Expected 201 for user creation, got {resp.status_code}: {resp.text}"
    
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create first article
    article_payload = {
        "article": {
            "title": "Duplicate Title Article",
            "description": "First article with duplicate title",
            "body": "Body of the first article"
        }
    }
    resp1 = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp1.status_code == 201, f"Expected 201 for first article creation, got {resp1.status_code}: {resp1.text}"
    
    slug1 = resp1.json()["slug"]
    assert slug1.startswith("duplicate-title-article-"), f"Expected slug to start with 'duplicate-title-article-', got '{slug1}'"

    # Create second article with same title
    article_payload2 = {
        "article": {
            "title": "Duplicate Title Article",
            "description": "Second article with duplicate title",
            "body": "Body of the second article"
        }
    }
    resp2 = requests.post(f"{BASE_URL}/articles", json=article_payload2, headers=headers)
    assert resp2.status_code == 201, f"Expected 201 for second article creation, got {resp2.status_code}: {resp2.text}"
    
    slug2 = resp2.json()["slug"]
    assert slug2.startswith("duplicate-title-article-"), f"Expected slug to start with 'duplicate-title-article-', got '{slug2}'"

    # Verify slugs are different
    assert slug1 != slug2, f"Expected slugs to be different, but both are '{slug1}'"
