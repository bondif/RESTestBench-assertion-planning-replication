import pytest
import requests
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def test_article_creation_generates_slug_and_retrievable_by_slug():
    """
    Verify that:
    1. Article creation generates a slug correctly from the title
    2. The article can be retrieved by its slug
    """
    # Step 1: Register a new user
    username = generate_unique_username()
    email = generate_unique_email()
    password = "TestPassword123!"
    
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    
    user_data = register_response.json()
    assert "user" in user_data, "Response should contain 'user' key"
    token = user_data["user"]["token"]
    assert token, "Token should not be empty"
    
    # Step 2: Create an article with a specific title
    title = "My Test Article Title"
    description = "This is a test article description"
    body = "This is the body of the test article"
    tag_list = ["test", "pytest"]
    
    article_payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": tag_list
        }
    }
    
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    
    article_data = create_response.json()
    
    # Verify the article was created with expected fields
    assert "slug" in article_data, "Created article should have a slug"
    assert "title" in article_data, "Created article should have a title"
    assert "description" in article_data, "Created article should have a description"
    assert "body" in article_data, "Created article should have a body"
    assert "tagList" in article_data, "Created article should have tagList"
    assert "created" in article_data, "Created article should have created timestamp"
    assert "updated" in article_data, "Created article should have updated timestamp"
    assert "favoriteCount" in article_data, "Created article should have favoriteCount"
    
    # Verify the title matches what we sent
    assert article_data["title"] == title, f"Title mismatch: expected '{title}', got '{article_data['title']}'"
    assert article_data["description"] == description, "Description mismatch"
    assert article_data["body"] == body, "Body mismatch"
    assert article_data["tagList"] == tag_list, "TagList mismatch"
    
    # Step 3: Verify the slug is generated correctly from the title
    slug = article_data["slug"]
    assert slug, "Slug should not be empty"
    
    # The slug should be derived from the title
    # Common slug generation: lowercase, replace spaces with hyphens, remove special characters
    expected_slug = title.lower().replace(" ", "-")
    # Some implementations might strip non-alphanumeric characters except hyphens
    # Let's verify the slug contains the key words from the title
    assert "my" in slug.lower(), f"Slug should contain 'my': {slug}"
    assert "test" in slug.lower(), f"Slug should contain 'test': {slug}"
    assert "article" in slug.lower(), f"Slug should contain 'article': {slug}"
    assert "title" in slug.lower(), f"Slug should contain 'title': {slug}"
    
    # The slug should be URL-safe (no spaces, no special characters)
    assert " " not in slug, "Slug should not contain spaces"
    assert slug == slug.strip(), "Slug should not have leading/trailing whitespace"
    
    # Step 4: Retrieve the article by slug
    get_response = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_response.status_code == 200, f"Failed to retrieve article by slug: {get_response.text}"
    
    retrieved_data = get_response.json()
    assert "article" in retrieved_data, "Response should contain 'article' key"
    
    retrieved_article = retrieved_data["article"]
    
    # Verify the retrieved article matches the created one
    assert retrieved_article["slug"] == slug, f"Slug mismatch: expected '{slug}', got '{retrieved_article['slug']}'"
    assert retrieved_article["title"] == title, f"Title mismatch in retrieved article: expected '{title}', got '{retrieved_article['title']}'"
    assert retrieved_article["description"] == description, "Description mismatch in retrieved article"
    assert retrieved_article["body"] == body, "Body mismatch in retrieved article"
    assert retrieved_article["tagList"] == tag_list, "TagList mismatch in retrieved article"
    assert retrieved_article["favoriteCount"] == 0, "New article should have 0 favorites"
    
    # Verify the author is the user who created it
    assert "author" in retrieved_article, "Retrieved article should have author"
    assert retrieved_article["author"]["username"] == username, f"Author username mismatch: expected '{username}', got '{retrieved_article['author']['username']}'"
    
    # Step 5: Verify that retrieving with an incorrect slug returns an error
    wrong_slug = "non-existent-article-slug-12345"
    wrong_response = requests.get(f"{BASE_URL}/articles/{wrong_slug}")
    assert wrong_response.status_code == 422, f"Expected 422 for non-existent article, got {wrong_response.status_code}"
