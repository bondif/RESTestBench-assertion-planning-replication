import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_article_pagination():
    # Create a unique user
    unique_id = str(uuid.uuid4())
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    # Register user
    resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password
            }
        }
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create 5 articles
    titles = ["Article 1", "Article 2", "Article 3", "Article 4", "Article 5"]
    for title in titles:
        resp = requests.post(
            f"{BASE_URL}/articles",
            headers=headers,
            json={
                "article": {
                    "title": title,
                    "description": f"Description for {title}",
                    "body": f"Body for {title}"
                }
            }
        )
        assert resp.status_code == 201, f"Article creation failed for {title}: {resp.text}"

    # GET /api/articles?limit=2
    resp1 = requests.get(f"{BASE_URL}/articles", params={"limit": 2})
    assert resp1.status_code == 200, f"GET articles limit=2 failed: {resp1.text}"
    data1 = resp1.json()
    
    # Assert articlesCount is 5
    assert data1["articlesCount"] == 5, f"Expected articlesCount to be 5, got {data1['articlesCount']}"
    
    # Assert articles array has exactly 2 items
    assert len(data1["articles"]) == 2, f"Expected 2 articles, got {len(data1['articles'])}"
    
    first_two_slugs = [a["slug"] for a in data1["articles"]]

    # GET /api/articles?limit=2&offset=2
    resp2 = requests.get(f"{BASE_URL}/articles", params={"limit": 2, "offset": 2})
    assert resp2.status_code == 200, f"GET articles limit=2 offset=2 failed: {resp2.text}"
    data2 = resp2.json()
    
    # Assert articles array has exactly 2 items
    assert len(data2["articles"]) == 2, f"Expected 2 articles, got {len(data2['articles'])}"
    
    second_two_slugs = [a["slug"] for a in data2["articles"]]
    
    # Assert articles are different from the first request
    assert set(first_two_slugs).isdisjoint(set(second_two_slugs)), \
        f"Articles in offset request should be different from first request. First: {first_two_slugs}, Second: {second_two_slugs}"

    # GET /api/articles?limit=10
    resp3 = requests.get(f"{BASE_URL}/articles", params={"limit": 10})
    assert resp3.status_code == 200, f"GET articles limit=10 failed: {resp3.text}"
    data3 = resp3.json()
    
    # Assert articles array contains all 5 created articles
    all_slugs = [a["slug"] for a in data3["articles"]]
    for title in titles:
        # Find the slug for this title from the created articles
        # We need to map titles to slugs. Let's fetch them or check if any article has this title.
        # Since we created them, we can just check if the titles are present in the returned articles.
        pass
    
    # Better approach: check that the 5 titles we created are present in the returned articles
    returned_titles = [a["title"] for a in data3["articles"]]
    for title in titles:
        assert title in returned_titles, f"Title '{title}' not found in returned articles: {returned_titles}"
    
    # Also ensure we have at least 5 articles (could be more if other users created articles, but requirement says "all 5 created articles")
    # The assertion "contains all 5 created articles" is satisfied if all 5 titles are present.
