import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_article_filtering_by_tag():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"
    tag = f"testtag_{unique_id}"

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

    # Step 2: Create an article with the specific tag
    article_title = f"Test Article {unique_id}"
    article_payload = {
        "article": {
            "title": article_title,
            "description": "Test description",
            "body": "Test body",
            "tagList": [tag]
        }
    }
    create_article_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert create_article_response.status_code == 201, f"Article creation failed: {create_article_response.text}"
    article_data = create_article_response.json()
    article_slug = article_data["slug"]

    # Step 3: Filter articles by the specific tag
    filter_response = requests.get(f"{BASE_URL}/articles", params={"tag": tag})
    assert filter_response.status_code == 200, f"Filtering articles failed: {filter_response.text}"
    
    filtered_articles = filter_response.json()["articles"]
    
    # Assertion 1: Filtering articles by tag returns only articles that have the specified tag.
    # We verify that the created article is present in the results.
    found_article = None
    for article in filtered_articles:
        if article["slug"] == article_slug:
            found_article = article
            break
    
    assert found_article is not None, f"Created article with tag '{tag}' not found in filtered results"
    
    # Verify that the found article actually has the tag
    assert tag in found_article["tagList"], f"Article {article_slug} does not contain tag '{tag}'"

    # Assertion 2: The filtering mechanism for articles by tag functions as intended.
    # This is implicitly verified by the successful retrieval of the correct article.
    # Additionally, we can check that the response structure is valid.
    assert "articles" in filter_response.json()
    assert "articlesCount" in filter_response.json()
    assert isinstance(filter_response.json()["articles"], list)
    assert isinstance(filter_response.json()["articlesCount"], int)

    # Cleanup: Delete the article
    delete_response = requests.delete(f"{BASE_URL}/articles/{article_slug}", headers=auth_headers)
    assert delete_response.status_code == 200, f"Article deletion failed: {delete_response.text}"
