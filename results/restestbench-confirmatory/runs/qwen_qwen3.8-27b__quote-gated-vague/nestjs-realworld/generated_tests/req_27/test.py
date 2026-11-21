import pytest
import requests
import uuid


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

    # Step 2: Verify the user follows nobody by checking their profile or just proceeding 
    # since a newly registered user follows nobody by default.
    # We can optionally verify via /user or /profiles/{username}, but the requirement 
    # implies the state is "follows nobody". A new user satisfies this.

    # Step 3: Get the feed for this user
    feed_response = requests.get(f"{BASE_URL}/articles/feed", headers=auth_headers)
    assert feed_response.status_code == 200, f"Feed request failed: {feed_response.text}"

    feed_data = feed_response.json()
    
    # Assertion: The feed must be empty
    assert "articles" in feed_data, "Response missing 'articles' key"
    assert "articlesCount" in feed_data, "Response missing 'articlesCount' key"
    
    # The core assertion from planned_assertions:
    # "The feed returned for a user who follows nobody must be empty."
    assert feed_data["articles"] == [], f"Expected empty feed, but got {len(feed_data['articles'])} articles"
    assert feed_data["articlesCount"] == 0, f"Expected articlesCount to be 0, but got {feed_data['articlesCount']}"
