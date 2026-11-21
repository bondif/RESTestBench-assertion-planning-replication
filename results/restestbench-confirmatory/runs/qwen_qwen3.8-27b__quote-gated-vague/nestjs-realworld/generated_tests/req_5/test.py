import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_article_deletion_removes_article_from_system():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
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
    article_payload = {
        "article": {
            "title": article_title,
            "description": "A test article for deletion verification",
            "body": "This is the body of the test article.",
            "tagList": ["test", "deletion"]
        }
    }
    create_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    article_data = create_response.json()
    slug = article_data["slug"]

    # Step 3: Verify the article exists before deletion
    get_article_response = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_article_response.status_code == 200, f"Article not found before deletion: {get_article_response.text}"
    assert get_article_response.json()["article"]["slug"] == slug

    # Step 4: Delete the article
    delete_response = requests.delete(f"{BASE_URL}/articles/{slug}", headers=auth_headers)
    assert delete_response.status_code == 200, f"Article deletion failed: {delete_response.text}"

    # Step 5: Verify the article is removed from the system
    # Attempt to get the article again; it should no longer exist
    get_deleted_article_response = requests.get(f"{BASE_URL}/articles/{slug}")
    # The API should return an error (404 or 422) since the article is deleted
    assert get_deleted_article_response.status_code in [404, 422], \
        f"Article still exists after deletion. Status: {get_deleted_article_response.status_code}, Body: {get_deleted_article_response.text}"
