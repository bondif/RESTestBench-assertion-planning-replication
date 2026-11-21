import pytest
import requests
import uuid


def test_article_pagination():
    base_url = "http://localhost:3000/api"
    
    # Create a unique user
    unique_id = str(uuid.uuid4())
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"
    
    # Register user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    resp = requests.post(f"{base_url}/users", json=register_payload)
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    user_data = resp.json()["user"]
    token = user_data["token"]
    headers = {"Authorization": f"Token {token}"}
    
    # Create 5 articles
    titles = ["Article 1", "Article 2", "Article 3", "Article 4", "Article 5"]
    for i, title in enumerate(titles):
        article_payload = {
            "article": {
                "title": title,
                "description": f"Description for {title}",
                "body": f"Body for {title}"
            }
        }
        resp = requests.post(f"{base_url}/articles", json=article_payload, headers=headers)
        assert resp.status_code == 201, f"Article creation failed for {title}: {resp.text}"
    
    # GET /api/articles?limit=2
    resp1 = requests.get(f"{base_url}/articles", params={"limit": 2})
    assert resp1.status_code == 200, f"GET articles limit=2 failed: {resp1.text}"
    data1 = resp1.json()
    
    # Assert articlesCount is 5
    assert data1["articlesCount"] == 5, f"Expected articlesCount to be 5, got {data1['articlesCount']}"
    
    # Assert articles array has exactly 2 items
    assert len(data1["articles"]) == 2, f"Expected 2 articles, got {len(data1['articles'])}"
    
    # GET /api/articles?limit=2&offset=2
    resp2 = requests.get(f"{base_url}/articles", params={"limit": 2, "offset": 2})
    assert resp2.status_code == 200, f"GET articles limit=2 offset=2 failed: {resp2.text}"
    data2 = resp2.json()
    
    # Assert articles array has exactly 2 items
    assert len(data2["articles"]) == 2, f"Expected 2 articles, got {len(data2['articles'])}"
    
    # Assert articles are different from first request
    slugs1 = {a["slug"] for a in data1["articles"]}
    slugs2 = {a["slug"] for a in data2["articles"]}
    assert slugs1.isdisjoint(slugs2), f"Articles in second request should be different from first. Overlap: {slugs1 & slugs2}"
    
    # GET /api/articles?limit=10
    resp3 = requests.get(f"{base_url}/articles", params={"limit": 10})
    assert resp3.status_code == 200, f"GET articles limit=10 failed: {resp3.text}"
    data3 = resp3.json()
    
    # Assert articles array has all 5 items
    assert len(data3["articles"]) == 5, f"Expected 5 articles, got {len(data3['articles'])}"
    
    # Verify all 5 created articles are present
    slugs3 = {a["slug"] for a in data3["articles"]}
    for title in titles:
        # Find the slug for this title
        found = False
        for a in data3["articles"]:
            if a["title"] == title:
                found = True
                break
        assert found, f"Article '{title}' not found in response with limit=10"
