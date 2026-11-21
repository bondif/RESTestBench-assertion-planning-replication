import pytest
import requests
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def test_articles_returned_in_descending_order_by_created_date():
    # Register a new user to get a token
    unique_suffix = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_suffix}"
    email = f"test_{unique_suffix}@example.com"
    password = "password123"

    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }

    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    token = register_response.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create two articles with distinct creation times
    # First article (older)
    article1_payload = {
        "article": {
            "title": f"Article 1 {unique_suffix}",
            "description": "First article",
            "body": "Body of first article"
        }
    }
    resp1 = requests.post(f"{BASE_URL}/articles", json=article1_payload, headers=headers)
    assert resp1.status_code == 201, f"Failed to create first article: {resp1.text}"
    article1 = resp1.json()
    created1 = article1["created"]

    # Wait to ensure distinct timestamps
    time.sleep(1.1)

    # Second article (newer)
    article2_payload = {
        "article": {
            "title": f"Article 2 {unique_suffix}",
            "description": "Second article",
            "body": "Body of second article"
        }
    }
    resp2 = requests.post(f"{BASE_URL}/articles", json=article2_payload, headers=headers)
    assert resp2.status_code == 201, f"Failed to create second article: {resp2.text}"
    article2 = resp2.json()
    created2 = article2["created"]

    # Fetch articles filtered by author to ensure we get our articles
    fetch_response = requests.get(
        f"{BASE_URL}/articles",
        params={"author": username, "limit": 10},
        headers=headers
    )
    assert fetch_response.status_code == 200, f"Failed to fetch articles: {fetch_response.text}"
    data = fetch_response.json()
    articles = data["articles"]

    # Structural precondition: we should have at least the two articles we created
    assert len(articles) >= 2, f"Expected at least 2 articles, got {len(articles)}"

    # Verify descending order by created date
    for i in range(len(articles) - 1):
        current_created = articles[i]["created"]
        next_created = articles[i + 1]["created"]
        assert current_created >= next_created, (
            f"Articles not in descending order by created date: "
            f"article[{i}].created={current_created} < article[{i+1}].created={next_created}"
        )
