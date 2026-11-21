import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_delete_article_flow():
    # Step 1: Create a user
    user_payload = {
        "user": {
            "username": "deleteuser1",
            "email": "deleteuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}"
    
    # Extract token from user response
    user_data = resp.json()
    token = user_data["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "Article To Delete",
            "description": "A test article",
            "body": "This is a test article body."
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}"
    
    # Extract slug from article response
    article_data = resp.json()
    slug = article_data.get("slug")
    assert slug is not None and slug != "", "Slug should be non-empty"

    # Step 3: Verify the article can be retrieved via GET
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"

    # Step 4: Delete the article
    resp = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"

    # Step 5: Attempt to GET the article by slug again
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    
    # Verify the response body is an empty object
    body = resp.json()
    assert body == {}, f"Expected empty object {{}}, got {body}"
