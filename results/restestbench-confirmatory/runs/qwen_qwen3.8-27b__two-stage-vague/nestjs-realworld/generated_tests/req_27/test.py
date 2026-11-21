import requests
import uuid
import pytest

BASE_URL = "http://localhost:3000/api"


def test_empty_feed_when_user_follows_nobody():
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
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    
    user_data = register_response.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Verify the user follows nobody (implicitly, as a new user)
    # We don't need to explicitly check this, but we ensure we don't follow anyone.
    
    # Step 3: Get the feed
    feed_response = requests.get(f"{BASE_URL}/articles/feed", headers=auth_headers)
    
    # Assertion 1: HTTP status code is 200
    assert feed_response.status_code == 200, f"Expected 200, got {feed_response.status_code}: {feed_response.text}"
    
    # Parse response body
    feed_data = feed_response.json()
    
    # Assertion 2: 'articles' field is an empty list
    assert "articles" in feed_data, "Response body missing 'articles' field"
    assert feed_data["articles"] == [], f"Expected empty list for 'articles', got: {feed_data['articles']}"
    
    # Assertion 3: 'articlesCount' field is 0
    assert "articlesCount" in feed_data, "Response body missing 'articlesCount' field"
    assert feed_data["articlesCount"] == 0, f"Expected 0 for 'articlesCount', got: {feed_data['articlesCount']}"
