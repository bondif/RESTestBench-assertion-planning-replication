import time
import uuid
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_article_updated_timestamp_changes_but_created_remains_unchanged():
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
    article_description = f"Description {unique_id}"
    article_body = f"Body {unique_id}"
    
    create_article_payload = {
        "article": {
            "title": article_title,
            "description": article_description,
            "body": article_body
        }
    }
    create_response = requests.post(f"{BASE_URL}/articles", json=create_article_payload, headers=auth_headers)
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    
    article_data = create_response.json()
    slug = article_data["slug"]
    original_created = article_data["created"]
    original_updated = article_data["updated"]

    # Ensure we have distinct timestamps to test the change
    # Sometimes created and updated are identical immediately after creation.
    # We need to wait a bit to ensure the 'updated' timestamp will definitely change if the API updates it.
    time.sleep(1.1)

    # Step 3: Update the article
    new_title = f"Updated Title {unique_id}"
    update_article_payload = {
        "article": {
            "title": new_title
        }
    }
    update_response = requests.put(f"{BASE_URL}/articles/{slug}", json=update_article_payload, headers=auth_headers)
    assert update_response.status_code == 200, f"Article update failed: {update_response.text}"
    
    updated_article_data = update_response.json()["article"]
    new_created = updated_article_data["created"]
    new_updated = updated_article_data["updated"]

    # Assertions based on planned_assertions
    # 1. The article's updated timestamp changes after an update operation.
    assert new_updated != original_updated, "Updated timestamp did not change after update operation"
    
    # 2. The article's created timestamp remains unchanged after an update operation.
    assert new_created == original_created, "Created timestamp changed after update operation"

    # Cleanup: Delete the article
    delete_response = requests.delete(f"{BASE_URL}/articles/{slug}", headers=auth_headers)
    assert delete_response.status_code == 200, f"Article deletion failed: {delete_response.text}"
