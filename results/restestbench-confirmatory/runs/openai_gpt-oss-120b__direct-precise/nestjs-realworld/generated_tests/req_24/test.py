```python
import time
import datetime
import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def iso_to_dt(iso_str: str) -> datetime.datetime:
    """Convert ISO8601 string (with optional trailing Z) to datetime."""
    if iso_str.endswith("Z"):
        iso_str = iso_str[:-1]
    # fromisoformat supports microseconds but not always Z
    return datetime.datetime.fromisoformat(iso_str)


def test_articles_order_by_created_desc():
    # ---------- Register user ----------
    register_payload = {
        "user": {
            "username": "orderuser1",
            "email": "orderuser1@test.com",
            "password": "pass123"
        }
    }
    r = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert r.status_code == 201, f"User registration failed: {r.text}"
    reg_data = r.json()
    assert "user" in reg_data, "Response missing 'user' key"
    user = reg_data["user"]
    for field in ("username", "email", "token"):
        assert field in user, f"User object missing '{field}'"
        assert isinstance(user[field], str), f"User field '{field}' is not a string"
    assert user["username"] == "orderuser1"
    token = user["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # ---------- Helper to create an article ----------
    def create_article(title: str) -> dict:
        payload = {
            "article": {
                "title": title,
                "description": f"{title} description",
                "body": f"Body of {title}"
            }
        }
        resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=auth_headers)
        assert resp.status_code == 201, f"Article creation failed: {resp.text}"
        data = resp.json()
        # UnwrappedArticleResponse fields
        for key in ("slug", "title", "description", "body", "created", "updated", "favoriteCount", "comments"):
            assert key in data, f"Article response missing '{key}'"
        assert data["title"] == title
        assert isinstance(data["slug"], str)
        assert isinstance(data["created"], str)
        return data

    # ---------- Create three articles with delays ----------
    article1 = create_article("First Article")
    time.sleep(1.1)  # ensure at least 1 second difference
    article2 = create_article("Second Article")
    time.sleep(1.1)
    article3 = create_article("Third Article")

    slugs_in_creation_order = [article1["slug"], article2["slug"], article3["slug"]]

    # ---------- Retrieve all articles ----------
    resp = requests.get(f"{BASE_URL}/articles")
    assert resp.status_code == 200, f"GET /articles failed: {resp.text}"
    data = resp.json()
    assert "articles" in data and isinstance(data["articles"], list), "Missing or invalid 'articles' list"
    articles = data["articles"]
    # Verify each article object has required fields
    required_fields = {
        "slug", "title", "description", "tagList",
        "created", "updated", "favorited", "favoriteCount", "author"
    }
    for art in articles:
        missing = required_fields
