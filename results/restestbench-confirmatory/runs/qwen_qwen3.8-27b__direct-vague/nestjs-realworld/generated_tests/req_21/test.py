```python
import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_string(prefix="test"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def register_user():
    """Register a new user and return the token."""
    username = generate_unique_string("user")
    email = f"{username}@test.com"
    password = "password123"
    
    response = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password
            }
        }
    )
    assert response.status_code == 201, f"User registration failed: {response.text}"
    data = response.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"], username


def create_article(token, title, description, body):
    """Create an article and return the response data."""
    response = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": {
                "title": title,
                "description": description,
                "body": body,
                "tagList": ["test", "pytest"]
            }
        }
    )
    assert response.status_code == 201, f"Article creation failed: {response.text}"
    return response.json()


def get_article(token, slug):
    """Get an article by slug."""
    response = requests.get(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token}"}
    )
    assert response.status_code == 200, f"Article retrieval failed: {response.text}"
    return response.json()


def test_article_title_and_description_stored_and_retrieved():
    """
    Verify that article title and description are correctly stored and retrieved.
    
    This test:
    1. Registers a new user
    2. Creates an article with specific title and description
    3. Retrieves the article
    4. Verifies that the title and description match exactly what was sent
    """
    # Step 1: Register a new user
    token, username = register_user()
    
    # Step 2: Define specific title and description to test
    test_title = "Test Article Title with Special Characters: @#$%"
    test_description = "This is a test description with special characters: @#$% and unicode: éèêë"
    test_body = "This is the body of the test article."
    
    # Step 3: Create the article
    create_response = create_article(token, test_title, test_description, test_body)
    
    # Verify the creation response contains the correct title and description
    assert "slug" in create_response, "Created article response should contain a slug"
    assert create_response["title"] == test_title, \
        f"Title in creation response mismatch: expected '{test_title}', got '{create_response['title']}'"
    assert create_response["description"] == test_description, \
        f"Description in creation response mismatch: expected '{test_description}', got '{create_response['description']}'"
    
    slug = create_response["slug"]
    
    # Step 4: Retrieve the article
    get_response = get_article(token, slug)
    
    # Verify the retrieved article has the correct structure
    assert "article" in get_response, "Retrieved article response should contain 'article' key"
    article = get_response["article"]
    
    # Step 5: Verify title matches exactly
    assert "title" in article, "Retrieved article should contain 'title' field"
    assert article["title"] == test_title, \
        f"Retrieved title mismatch: expected '{test_title}', got '{article['title']}'"
    
    # Step 6: Verify description matches exactly
    assert "description" in article, "Retrieved article should contain 'description' field"
    assert article["description"] == test_description, \
        f"Retrieved description mismatch: expected '{test_description}', got '{article['description']}'"
    
    # Step 7: Verify other required fields are present
    assert "body" in article, "Retrieved article should contain 'body' field"
    assert article["body"] == test_body, \
        f"Retrieved body mismatch: expected '{test_body}', got '{article['body']}'"
    
    assert "slug" in article, "Retrieved article should contain 'slug' field"
    assert article["slug"] == slug, \
        f"Retrieved slug mismatch: expected '{slug}', got '{article['slug']}'"
    
    assert "tagList" in article, "Retrieved article should contain 'tagList' field"
    assert isinstance(article["tagList"], list), "tagList should be a list"
    assert "test" in article["tagList"], "tagList should contain 'test'"
    assert "pytest" in article["tagList"], "tagList should contain 'pytest'"
    
    assert "created" in article, "Retrieved article should contain 'created' field"
    assert "updated" in article, "Retrieved article should contain 'updated' field"
    assert "favoriteCount" in article, "Retrieved article should contain 'favoriteCount' field"
    assert isinstance(article["favoriteCount"], int), "favoriteCount should be an integer"
    assert article["favoriteCount"] == 0, "New article should have favoriteCount of 0"
    
    assert "author" in article, "Retrieved article should contain 'author' field"
    assert isinstance(article["author"], dict), "author should be a dictionary"
    assert article["author"]["username"] == username, \
        f"Author username mismatch: expected '{username}', got '{article['author']['username']}'"
    
    # Step 8: Test with different title and description to ensure no caching issues
    test_title_2 = "Second Test Article Title"
    test_description_2 = "Second test description"
    test_body_2 = "Second test body."
    
    create_response_2 = create_article(token, test_title_2, test_description_2, test_body_2)
    slug_2 = create_response_2["slug"]
    
    get_response_2 = get_article(token, slug_2)
    article_2 = get_response_2["article"]
    
    assert article_2["title"] == test_title_2, \
        f"Second article title mismatch: expected '{test_title_2}', got '{article_2['title']}'"
    assert article_2["description"] ==
