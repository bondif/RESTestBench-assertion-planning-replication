import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_article_title_and_description_stored_and_retrieved():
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

    # Step 2: Create an article with specific title and description
    original_title = f"Original Title {unique_id}"
    original_description = f"Original Description {unique_id}"
    article_body = f"Article body {unique_id}"

    create_article_payload = {
        "article": {
            "title": original_title,
            "description": original_description,
            "body": article_body
        }
    }
    create_response = requests.post(f"{BASE_URL}/articles", json=create_article_payload, headers=auth_headers)
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    article_data = create_response.json()
    slug = article_data["slug"]

    # Step 3: Retrieve the article and verify title and description
    get_response = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_response.status_code == 200, f"Article retrieval failed: {get_response.text}"
    retrieved_article = get_response.json()["article"]
    
    # Assertion 1: Title matches original
    assert retrieved_article["title"] == original_title, f"Title mismatch: expected {original_title}, got {retrieved_article['title']}"
    # Assertion 2: Description matches original
    assert retrieved_article["description"] == original_description, f"Description mismatch: expected {original_description}, got {retrieved_article['description']}"

    # Step 4: Update the article with new title and description
    updated_title = f"Updated Title {unique_id}"
    updated_description = f"Updated Description {unique_id}"

    update_article_payload = {
        "article": {
            "title": updated_title,
            "description": updated_description
        }
    }
    update_response = requests.put(f"{BASE_URL}/articles/{slug}", json=update_article_payload, headers=auth_headers)
    assert update_response.status_code == 200, f"Article update failed: {update_response.text}"

    # Step 5: Retrieve the article again and verify updated title and description
    get_response_updated = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_response_updated.status_code == 200, f"Article retrieval after update failed: {get_response_updated.text}"
    updated_retrieved_article = get_response_updated.json()["article"]

    # Assertion 3: Title matches updated title
    assert updated_retrieved_article["title"] == updated_title, f"Updated title mismatch: expected {updated_title}, got {updated_retrieved_article['title']}"
    # Assertion 4: Description matches updated description
    assert updated_retrieved_article["description"] == updated_description, f"Updated description mismatch: expected {updated_description}, got {updated_retrieved_article['description']}"

    # Cleanup: Delete the article
    delete_response = requests.delete(f"{BASE_URL}/articles/{slug}", headers=auth_headers)
    assert delete_response.status_code == 200, f"Article deletion failed: {delete_response.text}"
