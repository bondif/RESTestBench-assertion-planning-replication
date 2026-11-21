import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_article_creation_associates_author():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"
    bio = f"Test bio {unique_id}"
    image = f"https://example.com/image_{unique_id}.png"

    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
            "bio": bio,
            "image": image
        }
    }
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    
    user_data = register_response.json()["user"]
    token = user_data["token"]
    registered_username = user_data["username"]
    registered_bio = user_data["bio"]
    registered_image = user_data["image"]

    # Step 2: Create an article with the authenticated user
    article_payload = {
        "article": {
            "title": f"Test Article {unique_id}",
            "description": f"Test Description {unique_id}",
            "body": f"Test Body {unique_id}",
            "tagList": ["test", "pytest"]
        }
    }
    headers = {
        "Authorization": f"Token {token}"
    }
    
    create_article_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_article_response.status_code == 201, f"Article creation failed: {create_article_response.text}"
    
    article_data = create_article_response.json()
    
    # Assertions based on planned_assertions
    # 1. The response from creating an article includes an author object.
    assert "author" in article_data, "Article response does not contain an 'author' object"
    author = article_data["author"]
    
    # 2. The username in the article's author object matches the username of the authenticated user who created the article.
    assert author["username"] == registered_username, f"Author username mismatch: expected {registered_username}, got {author['username']}"
    
    # 3. The bio in the article's author object matches the bio of the authenticated user who created the article.
    assert author["bio"] == registered_bio, f"Author bio mismatch: expected {registered_bio}, got {author['bio']}"
    
    # 4. The image in the article's author object matches the image of the authenticated user who created the article.
    assert author["image"] == registered_image, f"Author image mismatch: expected {registered_image}, got {author['image']}"
