```python
import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_user_deletion_blocked_by_article():
    # -------------------------------------------------
    # 1. Register user1
    # -------------------------------------------------
    register_payload = {
        "user": {
            "username": "orphanauthor1",
            "email": "orphanauthor1@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert resp.status_code == 201, f"Unexpected status {resp.status_code} on user registration"
    data = resp.json()
    assert isinstance(data, dict) and "user" in data, "Response missing 'user' key"
    user = data["user"]
    for field in ("username", "email", "token"):
        assert field in user, f"User object missing '{field}'"
    assert user["username"] == "orphanauthor1"
    assert user["email"] == "orphanauthor1@test.com"
    token = user["token"]
    assert isinstance(token, str) and token, "Invalid token received"

    auth_headers = {"Authorization": f"Token {token}"}

    # -------------------------------------------------
    # 2. Create an article as user1
    # -------------------------------------------------
    article_payload = {
        "article": {
            "title": "Orphan Article Test",
            "description": "Test description",
            "body": "Test body content",
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert resp.status_code == 201, f"Unexpected status {resp.status_code} on article creation"
    article_data = resp.json()
    assert isinstance(article_data, dict) and "slug" in article_data, "Article response missing 'slug'"
    slug = article_data["slug"]
    assert isinstance(slug, str) and slug, "Invalid slug received"

    # -------------------------------------------------
    # 3. Verify article appears in global list
