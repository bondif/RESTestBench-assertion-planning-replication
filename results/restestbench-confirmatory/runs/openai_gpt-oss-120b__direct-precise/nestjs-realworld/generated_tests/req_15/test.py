```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def auth_headers():
    # Create a unique user
    uid = uuid.uuid4().hex[:8]
    user_payload = {
        "user": {
            "username": f"testuser_{uid}",
            "email": f"test_{uid}@example.com",
            "password": "Password123!"
        }
    }
    create_resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert create_resp.status_code == 201, f"User creation failed: {create_resp.text}"
    user_data = create_resp.json()["user"]
    token = user_data["token"]
    return {"Authorization": f"Token {token}"}


def test_article_pagination(auth_headers):
    # 1. Create 5 articles with specific titles
    created_slugs = []
    for i in range(1, 6):
        article_payload = {
            "article": {
                "title": f"Article {i}",
                "description": f"Description {i}",
                "body": f"Body {i}"
            }
        }
        resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
        assert resp.status_code == 201, f"Article creation {i} failed: {resp.text}"
        data = resp.json()
        # The response schema for POST /articles is UnwrappedArticleResponse
        # It contains at least a 'slug' field
        assert "slug" in data, f"Missing slug in creation response {i}"
        created_slugs.append(data["slug"])

    # 2. GET first page with limit=2
    resp1 = requests.get(f"{BASE_URL}/articles", params={"limit": 2}, headers=auth_headers)
    assert resp1.status_code == 200, f"GET /articles?limit=2 failed: {resp1.text}"
    json1 = resp1.json()
    assert "articlesCount" in json1 and isinstance(json1["articlesCount"], int)
    assert json1["articlesCount"] == 5, "Total articlesCount should be 5"
    assert "articles" in json1 and isinstance(json1["articles"], list)
    assert len(json1["articles"]) == 2, "Expected 2 articles in first page"
    titles_page1 = [a["title"] for a in json1["articles"]]

    # 3. GET second page with limit=2 & offset=2
    resp2 = requests.get(
        f"{BASE_URL}/articles",
        params={"limit": 2, "offset": 2},
        headers=auth_headers,
    )
    assert resp2.status_code == 200, f"GET /articles?limit=2&offset=2 failed: {resp2.text}"
    json2 = resp2.json()
    assert
