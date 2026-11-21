import time
import uuid
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_article_updated_timestamp_changes_on_update_but_created_remains_unchanged():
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
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    user_data = register_response.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_title = f"Test Article {unique_id}"
    article_description = f"Description for {unique_id}"
    article_body = f"Body for {unique_id}"
    
    create_article_payload = {
        "article": {
            "title": article_title,
            "description": article_description,
            "body": article_body
        }
    }
    create_response = requests.post(f"{BASE_URL}/articles", json=create_article_payload, headers=auth_headers)
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    
    # The create response is unwrapped according to the spec (UnwrappedArticleResponse)
    created_article = create_response.json()
    slug = created_article["slug"]
    original_created = created_article["created"]
    original_updated = created_article["updated"]

    # Step 3: Wait a bit to ensure timestamps differ if the system has low resolution
    # Using a short sleep to ensure the 'updated' timestamp changes
    time.sleep(1.1)

    # Step 4: Update the article
    new_title = f"Updated Title {unique_id}"
    update_article_payload = {
        "article": {
            "title": new_title
        }
    }
    update_response = requests.put(f"{BASE_URL}/articles/{slug}", json=update_article_payload, headers=auth_headers)
    assert update_response.status_code == 200, f"Article update failed: {update_response.text}"
    
    # The update response is wrapped in 'article' according to the spec (SingleArticleResponse)
    updated_article_data = update_response.json()["article"]
    updated_created = updated_article_data["created"]
    updated_updated = updated_article_data["updated"]

    # Assertions based on planned_assertions
    # 1. The 'updated' timestamp of the article returned by PUT /articles/{slug} is different from the 'updated' timestamp of the article before the update.
    assert updated_updated != original_updated, f"Updated timestamp did not change. Original: {original_updated}, New: {updated_updated}"
    
    # 2. The 'created' timestamp of the article returned by PUT /articles/{slug} is identical to the 'created' timestamp of the article before the update.
    assert updated_created == original_created, f"Created timestamp changed. Original: {original_created}, New: {updated_created}"

    # Cleanup: Delete the article
    delete_response = requests.delete(f"{BASE_URL}/articles/{slug}", headers=auth_headers)
    # We don't strictly need to assert cleanup success for the test logic, but it's good practice
    # assert delete_response.status_code == 200
