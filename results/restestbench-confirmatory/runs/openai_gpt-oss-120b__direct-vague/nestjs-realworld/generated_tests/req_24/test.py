```python
import uuid
import time
from datetime import datetime
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def _register_user():
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "Password123!"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code in (200, 201), f"User registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Token missing in registration response"
    return data["user"]["token"]


def _create_article(token: str, title: str):
    payload = {
        "article": {
            "title": title,
            "description": f"Description for {title}",
            "body": f"Body content for {title}",
            "tagList": [],
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly, not wrapped
    for field in ("slug", "title", "description", "body", "created", "updated"):
        assert field in data, f"Missing field '{field}' in article creation response"
    return data["slug"]


def _parse_iso(dt_str: str) -> datetime:
    # Handles both Z and offset formats
    if dt_str.endswith("Z"):
        dt_str = dt_str.replace("Z", "+00:00")
    return datetime.fromisoformat(dt_str)


def test_articles_returned_descending_by_created_date():
    # 1. Register a new user and obtain auth token
    token = _register_user()

    # 2. Create three articles with a short delay to guarantee distinct timestamps
    titles = ["Article 1", "Article 2", "Article 3"]
    for title in titles:
        _create_article(token, title)
        time.sleep(1)  # ensure different `created` timestamps

    # 3. Retrieve the most recent articles (limit to the three we just created)
    resp = requests.get(f"{BASE_URL}/articles", params={"limit": 3})
    assert resp.status_code == 200, f"Fetching articles failed: {resp.text}"
    data = resp.json()
    assert "articles" in data and isinstance(data["articles"], list), "Missing 'articles' list"
    assert len(data["articles"]) >= 3, "Less than three articles returned"

    articles = data["articles"][:3]  # first three are the most recent according to API

    # 4. Verify ordering by `created` field (descending)
    created_dates = [_parse_iso(a["created"]) for a in articles]
    for i in range(len(created_dates) - 1):
        assert created_dates[i] >= created_dates[i + 1], (
            f"Article at index {i} is not newer than article at index {i+1}"
        )

    # 5. Verify that the titles appear in reverse creation order
    returned_titles = [a["title"] for a in articles]
    expected_order = list(reversed(titles))  # ["Article 3", "Article 2", "Article 1"]
