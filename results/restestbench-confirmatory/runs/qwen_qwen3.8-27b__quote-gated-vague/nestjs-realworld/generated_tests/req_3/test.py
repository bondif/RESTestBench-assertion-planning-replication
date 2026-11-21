import pytest
import requests
import uuid
import re

BASE_URL = "http://localhost:3000/api"


def generate_slug(title: str) -> str:
    """Generate a slug from a title following common conventions."""
    # Convert to lowercase
    slug = title.lower()
    # Replace spaces with hyphens
    slug = re.sub(r'\s+', '-', slug)
    # Remove non-alphanumeric characters except hyphens
    slug = re.sub(r'[^a-z0-9-]', '', slug)
    # Remove leading/trailing hyphens
    slug = slug.strip('-')
    return slug


def test_article_creation_generates_slug_and_retrieval_by_slug():
    # Generate unique identifiers
    unique_id = str(uuid.uuid4())
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"
    
    # Register a new user
    register_response = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password
            }
        }
    )
    assert register_response.status_code == 201, f"User registration failed: {register_response.text}"
    
    user_data = register_response.json()
    token = user_data["user"]["token"]
    
    # Define article title
    title = "Test Article Title For Slug Generation"
    description = "This is a test article"
    body = "This is the body of the test article"
    
    # Create an article
    article_payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body
        }
    }
    
    create_response = requests.post(
        f"{BASE_URL}/articles",
        json=article_payload,
        headers={
            "Authorization": f"Token {token}"
        }
    )
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    
    article_data = create_response.json()
    created_slug = article_data["slug"]
    
    # Assert that the slug is generated correctly from the title
    expected_slug = generate_slug(title)
    assert created_slug == expected_slug, f"Slug mismatch: expected '{expected_slug}', got '{created_slug}'"
    
    # Retrieve the article by slug
    get_response = requests.get(
        f"{BASE_URL}/articles/{created_slug}",
        headers={
            "Authorization": f"Token {token}"
        }
    )
    assert get_response.status_code == 200, f"Article retrieval failed: {get_response.text}"
    
    retrieved_article = get_response.json()["article"]
    assert retrieved_article["slug"] == created_slug, "Retrieved article slug does not match"
    assert retrieved_article["title"] == title, "Retrieved article title does not match"
