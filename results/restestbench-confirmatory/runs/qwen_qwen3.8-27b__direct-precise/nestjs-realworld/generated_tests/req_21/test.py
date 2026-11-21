import pytest
import requests


def test_article_title_and_description_persistence():
    base_url = "http://localhost:3000/api"
    
    # Step 1: Create user1
    user_data = {
        "user": {
            "username": "fieldsuser1",
            "email": "fieldsuser1@test.com",
            "password": "pass123"
        }
    }
    
    # Try to create user, if already exists, login
    response = requests.post(f"{base_url}/users", json=user_data)
    if response.status_code == 201:
        token = response.json()["user"]["token"]
    elif response.status_code == 422:
        # User already exists, login instead
        login_data = {
            "user": {
                "email": "fieldsuser1@test.com",
                "password": "pass123"
            }
        }
        login_response = requests.post(f"{base_url}/users/login", json=login_data)
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        token = login_response.json()["user"]["token"]
    else:
        pytest.fail(f"Unexpected response when creating user: {response.status_code} - {response.text}")
    
    # Step 2: Create an article
    article_data = {
        "article": {
            "title": "Test Article Title",
            "description": "Test article description content",
            "body": "This is the body of the test article."
        }
    }
    
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(f"{base_url}/articles", json=article_data, headers=headers)
    assert create_response.status_code == 201, f"Failed to create article: {create_response.status_code} - {create_response.text}"
    
    article = create_response.json()
    slug = article["slug"]
    assert slug is not None and isinstance(slug, str), "Slug should be a non-empty string"
    
    # Step 3: GET /api/articles/{slug}
    get_response = requests.get(f"{base_url}/articles/{slug}")
    assert get_response.status_code == 200, f"Failed to get article: {get_response.status_code} - {get_response.text}"
    
    response_data = get_response.json()
    assert "article" in response_data, "Response should contain 'article' key"
    
    fetched_article = response_data["article"]
    
    # Step 4: Verify title and description
    assert fetched_article["title"] == "Test Article Title", \
        f"Title mismatch: expected 'Test Article Title', got '{fetched_article['title']}'"
    
    assert fetched_article["description"] == "Test article description content", \
        f"Description mismatch: expected 'Test article description content', got '{fetched_article['description']}'"
