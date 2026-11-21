```python
import pytest
import requests
import time
from datetime import datetime

BASE_URL = "http://localhost:3000/api"


def test_articles_ordered_by_created_desc():
    # Step 1: Create user1
    user_payload = {
        "user": {
            "username": "orderuser1",
            "email": "orderuser1@test.com",
            "password": "pass123"
        }
    }
    
    # Try to create user, if already exists, login
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    if resp.status_code == 201:
        token = resp.json()["user"]["token"]
    elif resp.status_code == 422:
        # User already exists, login
        login_payload = {
            "user": {
                "email": "orderuser1@test.com",
                "password": "pass123"
            }
        }
        resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
        assert resp.status_code in [200, 201], f"Login failed: {resp.text}"
        token = resp.json()["user"]["token"]
    else:
        pytest.fail(f"Unexpected response when creating/logging in user: {resp.status_code} - {resp.text}")
    
    headers = {"Authorization": f"Token {token}"}
    
    # Step 2: Create article1 'First Article'
    article1_payload = {
        "article": {
            "title": "First Article",
            "description": "This is the first article",
            "body": "Body of the first article"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article1_payload, headers=headers)
    assert resp.status_code == 201, f"Failed to create article1: {resp.status_code} - {resp.text}"
    article1 = resp.json()
    assert article1["title"] == "First Article"
    
    # Wait at least 1 second
    time.sleep(1.1)
    
    # Step 3: Create article2 'Second Article'
    article2_payload = {
        "article": {
            "title": "Second Article",
            "description": "This is the second article",
            "body": "Body of the second article"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article2_payload, headers=headers)
    assert resp.status_code == 201, f"Failed to create article2: {resp.status_code} - {resp.text}"
    article2 = resp.json()
    assert article2["title"] == "Second Article"
    
    # Wait at least 1 second
    time.sleep(1.1)
    
    # Step 4: Create article3 'Third Article'
    article3_payload = {
        "article": {
            "title": "Third Article",
            "description": "This is the third article",
            "body": "Body of the third article"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article3_payload, headers=headers)
    assert resp.status_code == 201, f"Failed to create article3: {resp.status_code} - {resp.text}"
    article3 = resp.json()
    assert article3["title"] == "Third Article"
    
    # Step 5: GET /api/articles and verify ordering
    resp = requests.get(f"{BASE_URL}/articles", headers=headers)
    assert resp.status_code == 200, f"Failed to get articles: {resp.status_code} - {resp.text}"
    
    data = resp.json()
    assert "articles" in data, "Response does not contain 'articles' key"
    articles = data["articles"]
    
    # Find our three articles in the response
    our_articles = [a for a in articles if a["title"] in ["First Article", "Second Article", "Third Article"]]
    
    # We should have all three articles
    assert len(our_articles) == 3, f"Expected 3 articles, found {len(our_articles)}: {[a['title'] for a in our_articles]}"
    
    # Parse created timestamps
    def parse_timestamp(ts):
        # Handle ISO format timestamps
        return datetime.fromisoformat(ts.replace('Z', '+00:00'))
    
    # Get the created timestamps for our articles
    first_ts = parse_timestamp(article1["created"])
    second_ts = parse_timestamp(article2["created"])
    third_ts = parse_timestamp(article3["created"])
    
    # Verify that the timestamps are in the expected order (first < second < third)
    # Since we waited 1+ seconds between each creation, they should be strictly increasing
    assert first_ts < second_ts, f"Article1 created at {first_ts} should be before Article2 created at {second_ts}"
    assert second_ts < third_ts, f"Article2 created at {second_ts} should be before Article3 created at {third_ts}"
    
    # Now verify the ordering in the response
    # The articles should be ordered by created DESC (newest first)
    # So in the response, Third Article should come before Second Article, which should come before First Article
    
    # Find the indices of our articles in the response
    titles_in_order = [a["title"] for a in our_articles]
    
    # The expected order is: Third Article, Second Article, First Article
    # But we need to check the actual order in the full articles list
    
    # Get the positions of our articles in the full list
    positions = {}
    for i, article in enumerate(articles):
        if article["title"] in ["First Article", "Second Article", "Third Article"]:
            positions[article["title"]] = i
    
    assert "First Article" in positions, "First Article not found in response"
    assert "Second Article" in positions, "Second Article not found in response"
    assert "Third Article" in positions, "Third Article not found in response"
    
    # Verify descending order: Third (newest) should have the smallest index, First (oldest) should have the largest index
    # So: position of Third < position of Second < position of First
    assert positions["Third Article"] < positions["Second Article"], \
        f"Third Article (pos {positions['Third Article']}) should come before Second Article (pos {positions['Second Article']}) in DESC order"
    assert positions["Second Article"] < positions["First Article"], \
        f"Second Article (pos {positions['Second Article']}) should come before First Article (pos {positions['First
