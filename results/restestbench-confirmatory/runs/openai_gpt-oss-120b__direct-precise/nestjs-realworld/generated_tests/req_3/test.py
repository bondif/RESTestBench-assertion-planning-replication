```python
import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def test_create_and_retrieve_article():
    # ---------- Register user ----------
    register_payload = {
        "user": {
            "username": "author1",
            "email": "author1@test.com",
            "password": "pass123",
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code in (201, 422), f"Unexpected status {reg_resp.status_code}"
    if reg_resp.status_code == 201:
        reg_json = reg_resp.json()
        assert "user" in reg_json
        user = reg_json["user"]
        assert isinstance(user.get("username"), str)
        assert isinstance(user.get("email"), str)
        assert isinstance(user.get("token"), str)

    # ---------- Login ----------
    login_payload = {
        "user": {
            "email": "author1@test.com",
            "password": "pass123",
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code in (200, 201), f"Login failed with {login_resp.status_code}"
    login_json = login_resp.json()
    assert "user" in login_json
    token = login_json["user"].get("token")
    assert isinstance(token, str) and token, "Token missing in login response"

    auth_headers = {"Authorization": f"Token {token}"}

    # ---------- Create article ----------
    article_payload = {
        "article": {
            "title": "My Test Article",
            "description": "Test description",
            "body": "Article body content",
            "tagList": ["testing", "nestjs"],
        }
    }
    create_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=auth_headers
    )
    assert create_resp.status_code == 201, f"Create article returned {create_resp.status_code}"
    article_json = create_resp.json()

    # Verify required fields in unwrapped response
    for field in [
        "id",
        "slug",
        "title",
        "description",
        "body",
        "tagList",
        "created",
        "updated",
        "favoriteCount",
        "comments",
    ]:
        assert field in article_json, f"Missing field '{field}' in create response"

    assert article_json["title"] == "My Test Article"
    assert article_json["description"] == "Test description"
    assert isinstance(article_json["tagList"], list)
    assert "testing" in article_json["tagList"]
    assert "nestjs" in article_json["tagList"]

    slug = article_json["slug"]
    assert isinstance(slug, str)
    assert slug.startswith("my-test-article-")
    assert slug == slug.lower(), "Slug is not lowercase"

    # ---------- Retrieve
