import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_update_article_flow():
    # Step 1: Create a user
    user_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    response = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.text}"
    
    user_data = response.json()
    assert "user" in user_data
    token = user_data["user"]["token"]
    assert token, "Token should not be empty"
    
    auth_headers = {"Authorization": f"Token {token}"}
    
    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "Original Title",
            "description": "Original description",
            "body": "Original body"
        }
    }
    response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert response.status_code == 201, f"Expected 201, got {response.status_code}: {response.text}"
    
    article_data = response.json()
    assert "slug" in article_data
    slug = article_data["slug"]
    assert slug, "Slug should not be empty"
    
    # Verify initial article values
    assert article_data["title"] == "Original Title"
    assert article_data["description"] == "Original description"
    assert article_data["body"] == "Original body"
    
    # Step 3: Update the article via PUT
    update_payload = {
        "article": {
            "title": "Updated Title",
            "description": "Updated description"
        }
    }
    response = requests.put(f"{BASE_URL}/articles/{slug}", json=update_payload, headers=auth_headers)
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    
    updated_article_data = response.json()
    assert "article" in updated_article_data
    updated_article = updated_article_data["article"]
    
    # Verify the response article has updated values
    assert updated_article["title"] == "Updated Title", f"Expected 'Updated Title', got '{updated_article['title']}'"
    assert updated_article["description"] == "Updated description", f"Expected 'Updated description', got '{updated_article['description']}'"
    
    # Verify the slug in the response is unchanged
    assert updated_article["slug"] == slug, f"Expected slug '{slug}', got '{updated_article['slug']}'"
    
    # Step 4: Retrieve the article by the original slug
    response = requests.get(f"{BASE_URL}/articles/{slug}")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    
    retrieved_article_data = response.json()
    assert "article" in retrieved_article_data
    retrieved_article = retrieved_article_data["article"]
    
    # Verify the article has the updated values
    assert retrieved_article["title"] == "Updated Title", f"Expected 'Updated Title', got '{retrieved_article['title']}'"
    assert retrieved_article["description"] == "Updated description", f"Expected 'Updated description', got '{retrieved_article['description']}'"
    assert retrieved_article["slug"] == slug, f"Expected slug '{slug}', got '{retrieved_article['slug']}'"
