import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_duplicate_title_article_slugs_are_unique():
    # Step 1: Create user1
    user_payload = {
        "user": {
            "username": "sluguser1",
            "email": "sluguser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"Expected 201 for user creation, got {resp.status_code}: {resp.text}"
    
    user_data = resp.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create first article with title 'Duplicate Title Article'
    article_payload = {
        "article": {
            "title": "Duplicate Title Article",
            "description": "First duplicate article",
            "body": "Body of the first duplicate article"
        }
    }
    resp1 = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert resp1.status_code == 201, f"Expected 201 for first article creation, got {resp1.status_code}: {resp1.text}"
    
    article1 = resp1.json()
    slug1 = article1["slug"]

    # Step 3: Create second article with the SAME title 'Duplicate Title Article'
    article_payload2 = {
        "article": {
            "title": "Duplicate Title Article",
            "description": "Second duplicate article",
            "body": "Body of the second duplicate article"
        }
    }
    resp2 = requests.post(f"{BASE_URL}/articles", json=article_payload2, headers=auth_headers)
    assert resp2.status_code == 201, f"Expected 201 for second article creation, got {resp2.status_code}: {resp2.text}"
    
    article2 = resp2.json()
    slug2 = article2["slug"]

    # Step 4: Verify slugs are different
    assert slug1 != slug2, f"Expected slugs to be different, but both are '{slug1}'"

    # Step 5: Verify both slugs start with 'duplicate-title-article-'
    prefix = "duplicate-title-article-"
    assert slug1.startswith(prefix), f"Expected slug1 to start with '{prefix}', got '{slug1}'"
    assert slug2.startswith(prefix), f"Expected slug2 to start with '{prefix}', got '{slug2}'"
