import requests
import time
import pytest
from datetime import datetime


BASE_URL = "http://localhost:3000/api"


def test_article_timestamp_update_hook():
    """
    Test that the @BeforeUpdate hook correctly updates the 'updated' timestamp
    while keeping the 'created' timestamp unchanged when an article is updated.
    """
    # Step 1: Create a user
    user_payload = {
        "user": {
            "username": "timestampuser1",
            "email": "timestampuser1@test.com",
            "password": "pass123"
        }
    }
    
    # Try to create user, if already exists, login
    response = requests.post(f"{BASE_URL}/users", json=user_payload)
    if response.status_code == 201:
        token = response.json()["user"]["token"]
    elif response.status_code == 422:
        # User already exists, login instead
        login_payload = {
            "user": {
                "email": "timestampuser1@test.com",
                "password": "pass123"
            }
        }
        login_response = requests.post(f"{BASE_URL}/users/login", json=login_payload)
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        token = login_response.json()["user"]["token"]
    else:
        pytest.fail(f"Unexpected response when creating user: {response.status_code} - {response.text}")
    
    headers = {"Authorization": f"Token {token}"}
    
    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "Timestamp Test Article",
            "description": "A test article for timestamp verification",
            "body": "This is the body of the test article."
        }
    }
    
    create_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_response.status_code == 201, f"Failed to create article: {create_response.status_code} - {create_response.text}"
    
    article_data = create_response.json()
    slug = article_data["slug"]
    original_created = article_data["created"]
    original_updated = article_data["updated"]
    
    # Verify initial timestamps exist
    assert slug, "Slug should not be empty"
    assert original_created, "Created timestamp should not be empty"
    assert original_updated, "Updated timestamp should not be empty"
    
    # Step 3: Wait briefly to ensure timestamp difference
    time.sleep(1.1)
    
    # Step 4: Update the article with a new title
    update_payload = {
        "article": {
            "title": "Updated Timestamp Article"
        }
    }
    
    update_response = requests.put(f"{BASE_URL}/articles/{slug}", json=update_payload, headers=headers)
    assert update_response.status_code == 200, f"Failed to update article: {update_response.status_code} - {update_response.text}"
    
    # Step 5: GET the article to verify timestamps
    get_response = requests.get(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert get_response.status_code == 200, f"Failed to get article: {get_response.status_code} - {get_response.text}"
    
    article_after_update = get_response.json()["article"]
    
    # Verify the title was updated
    assert article_after_update["title"] == "Updated Timestamp Article", \
        f"Title should be updated to 'Updated Timestamp Article', got: {article_after_update['title']}"
    
    # Verify 'created' timestamp is unchanged
    assert article_after_update["created"] == original_created, \
        f"Created timestamp should remain unchanged. Original: {original_created}, After update: {article_after_update['created']}"
    
    # Verify 'updated' timestamp is different (newer) than the original
    assert article_after_update["updated"] != original_updated, \
        f"Updated timestamp should be different from original. Original: {original_updated}, After update: {article_after_update['updated']}"
    
    # Parse timestamps to verify the updated one is newer
    def parse_timestamp(ts):
        # Handle ISO format timestamps
        if ts.endswith('Z'):
            ts = ts[:-1] + '+00:00'
        return datetime.fromisoformat(ts)
    
    original_updated_dt = parse_timestamp(original_updated)
    new_updated_dt = parse_timestamp(article_after_update["updated"])
    
    assert new_updated_dt > original_updated_dt, \
        f"New updated timestamp should be newer than original. Original: {original_updated_dt}, New: {new_updated_dt}"
    
    # Cleanup: Delete the article
    delete_response = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert delete_response.status_code == 200, f"Failed to delete article: {delete_response.status_code} - {delete_response.text}"
