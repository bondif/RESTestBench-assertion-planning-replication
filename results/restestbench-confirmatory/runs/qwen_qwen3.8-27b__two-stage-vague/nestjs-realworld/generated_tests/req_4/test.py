import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_article_update_changes_fields_and_preserves_slug():
    # Generate unique identifiers to avoid conflicts
    unique_id = str(uuid.uuid4())
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    register_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_resp.status_code == 201, f"Registration failed: {register_resp.text}"
    user_data = register_resp.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    original_title = f"Original Title {unique_id}"
    original_description = f"Original Description {unique_id}"
    original_body = f"Original Body {unique_id}"
    
    create_article_payload = {
        "article": {
            "title": original_title,
            "description": original_description,
            "body": original_body,
            "tagList": ["test", "pytest"]
        }
    }
    create_resp = requests.post(f"{BASE_URL}/articles", json=create_article_payload, headers=auth_headers)
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.text}"
    article_data = create_resp.json()
    slug = article_data["slug"]
    
    # Step 3: Update the article
    new_title = f"Updated Title {unique_id}"
    new_description = f"Updated Description {unique_id}"
    new_body = f"Updated Body {unique_id}"
    
    update_article_payload = {
        "article": {
            "title": new_title,
            "description": new_description,
            "body": new_body
        }
    }
    update_resp = requests.put(f"{BASE_URL}/articles/{slug}", json=update_article_payload, headers=auth_headers)
    assert update_resp.status_code == 200, f"Article update failed: {update_resp.text}"
    
    updated_article = update_resp.json()["article"]
    
    # Assertions based on planned_assertions
    # 1. The title of the article is updated to the new title provided in the update request.
    assert updated_article["title"] == new_title, f"Title not updated. Expected: {new_title}, Got: {updated_article['title']}"
    
    # 2. The description of the article is updated to the new description provided in the update request.
    assert updated_article["description"] == new_description, f"Description not updated. Expected: {new_description}, Got: {updated_article['description']}"
    
    # 3. The body of the article is updated to the new body provided in the update request.
    assert updated_article["body"] == new_body, f"Body not updated. Expected: {new_body}, Got: {updated_article['body']}"
    
    # 4. The slug of the article remains unchanged after the update operation.
    assert updated_article["slug"] == slug, f"Slug changed. Expected: {slug}, Got: {updated_article['slug']}"
    
    # Cleanup: Delete the article
    delete_resp = requests.delete(f"{BASE_URL}/articles/{slug}", headers=auth_headers)
    assert delete_resp.status_code == 200, f"Article deletion failed: {delete_resp.text}"
