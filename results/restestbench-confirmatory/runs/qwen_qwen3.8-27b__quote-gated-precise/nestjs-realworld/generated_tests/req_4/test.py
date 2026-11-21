import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_update_article():
    # Create a user
    user_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"User creation failed: {resp.text}"
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create an article
    article_payload = {
        "article": {
            "title": "Original Title",
            "description": "Original description",
            "body": "Original body"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    article_data = resp.json()
    slug = article_data["slug"]

    # Update the article
    update_payload = {
        "article": {
            "title": "Updated Title",
            "description": "Updated description"
        }
    }
    resp = requests.put(f"{BASE_URL}/articles/{slug}", json=update_payload, headers=headers)
    
    # Verify response status is 200
    assert resp.status_code == 200, f"Article update failed: {resp.text}"
    
    update_response_data = resp.json()
    updated_article = update_response_data["article"]
    
    # Verify the response article has 'title' equal to 'Updated Title'
    assert updated_article["title"] == "Updated Title", f"Title mismatch: {updated_article['title']}"
    
    # Verify the response article has 'description' equal to 'Updated description'
    assert updated_article["description"] == "Updated description", f"Description mismatch: {updated_article['description']}"
    
    # Verify the slug in the response is unchanged
    assert updated_article["slug"] == slug, f"Slug changed: {updated_article['slug']} != {slug}"

    # Retrieve the article by the original slug
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Article retrieval failed: {resp.text}"
    
    retrieved_article = resp.json()["article"]
    
    # Verify the article has the updated values
    assert retrieved_article["title"] == "Updated Title", f"Retrieved title mismatch: {retrieved_article['title']}"
    assert retrieved_article["description"] == "Updated description", f"Retrieved description mismatch: {retrieved_article['description']}"
