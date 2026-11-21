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
    title = f"Test Title {unique_id}"
    description = f"Test Description {unique_id}"
    body = f"Test Body {unique_id}"
    
    article_payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body
        }
    }
    
    create_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    
    created_article = create_response.json()
    slug = created_article["slug"]
    
    # Step 3: Retrieve the article
    get_response = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_response.status_code == 200, f"Article retrieval failed: {get_response.text}"
    
    retrieved_article = get_response.json()["article"]
    
    # Assertions based on planned_assertions
    # 1. The article title is correctly stored and retrieved.
    assert retrieved_article["title"] == title, f"Title mismatch: expected '{title}', got '{retrieved_article['title']}'"
    
    # 2. The article description is correctly stored and retrieved.
    assert retrieved_article["description"] == description, f"Description mismatch: expected '{description}', got '{retrieved_article['description']}'"
    
    # Cleanup: Delete the article
    delete_response = requests.delete(f"{BASE_URL}/articles/{slug}", headers=auth_headers)
    # We don't strictly need to assert on cleanup for the test logic, but it's good practice
    # The requirement only asks to verify storage and retrieval.
