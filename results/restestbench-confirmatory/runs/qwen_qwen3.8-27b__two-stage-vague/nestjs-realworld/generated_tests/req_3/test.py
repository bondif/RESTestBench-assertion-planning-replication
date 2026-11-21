import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_article_creation_generates_slug_and_retrieval_by_slug():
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
    token = register_response.json()["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    title = "My Test Article Title"
    description = "This is a test description"
    body = "This is the body of the test article"
    
    # Expected slug generation: lowercased, spaces replaced with hyphens
    expected_slug = title.lower().replace(" ", "-")
    
    article_payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body
        }
    }
    
    create_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    
    # Assertion 1: POST /articles returns a 201 status code
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    
    created_article = create_response.json()
    
    # Assertion 2: The slug returned in the POST /articles response is correctly generated from the provided title
    assert created_article["slug"] == expected_slug, f"Slug mismatch: expected {expected_slug}, got {created_article['slug']}"
    
    # Step 3: Retrieve the article by slug
    get_response = requests.get(f"{BASE_URL}/articles/{expected_slug}")
    
    # Assertion 3: GET /articles/{slug} returns a 200 status code
    assert get_response.status_code == 200, f"Article retrieval failed: {get_response.text}"
    
    retrieved_article = get_response.json()["article"]
    
    # Assertion 4: The article object returned by GET /articles/{slug} matches the article created in the POST /articles request (specifically, the title and slug fields are identical)
    assert retrieved_article["title"] == title, f"Title mismatch: expected {title}, got {retrieved_article['title']}"
    assert retrieved_article["slug"] == expected_slug, f"Slug mismatch in retrieval: expected {expected_slug}, got {retrieved_article['slug']}"
