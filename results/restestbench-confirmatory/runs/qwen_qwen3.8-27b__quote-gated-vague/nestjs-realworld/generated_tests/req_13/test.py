import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_article_filtering_by_author():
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
    register_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_resp.status_code == 201, f"Registration failed: {register_resp.text}"
    user_data = register_resp.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article as this user
    article_title = f"Test Article {unique_id}"
    article_payload = {
        "article": {
            "title": article_title,
            "description": "Test description",
            "body": "Test body",
            "tagList": ["test"]
        }
    }
    create_article_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert create_article_resp.status_code == 201, f"Article creation failed: {create_article_resp.text}"
    article_data = create_article_resp.json()
    slug = article_data["slug"]

    # Step 3: Filter articles by the author's username
    filter_resp = requests.get(f"{BASE_URL}/articles", params={"author": username})
    assert filter_resp.status_code == 200, f"Filtering articles failed: {filter_resp.text}"
    
    articles_data = filter_resp.json()
    articles = articles_data["articles"]
    
    # Assertion: Verify that the returned articles are all authored by the specified user
    for article in articles:
        assert article["author"]["username"] == username, \
            f"Expected all articles to be authored by '{username}', but found article by '{article['author']['username']}'"
    
    # Additionally, verify that the created article is present in the filtered results
    slugs = [a["slug"] for a in articles]
    assert slug in slugs, f"Created article with slug '{slug}' not found in filtered results for author '{username}'"
