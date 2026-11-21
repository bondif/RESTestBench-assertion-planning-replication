```python
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_comment_flow():
    # 1. Register user
    register_payload = {
        "user": {
            "username": "commentuser1",
            "email": "commentuser1@test.com",
            "password": "pass123"
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code == 201, f"User registration failed: {reg_resp.text}"
    reg_data = reg_resp.json()
    assert "user" in reg_data
    assert reg_data["user"]["username"] == "commentuser1"
    assert reg_data["user"]["email"] == "commentuser1@test.com"

    # 2. Login to obtain token
    login_payload = {
        "user": {
            "email": "commentuser1@test.com",
            "password": "pass123"
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "user" in login_data
    token = login_data["user"].get("token")
    assert isinstance(token, str) and token, "Token not present in login response"

    auth_headers = {"Authorization": f"Token {token}"}

    # 3. Create an article
    article_payload = {
        "article": {
            "title": "Comment Test Article",
            "description": "Testing comments",
            "body": "This is the body of the test article."
        }
    }
    article_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert article_resp.status_code == 201, f"Article creation failed: {article_resp.text}"
    article_data = article_resp.json()
    # UnwrappedArticleResponse returns fields at top level
    for field in ("slug", "title", "description", "body"):
        assert field in article_data, f"Missing '{field}' in article response"
    slug = article_data["slug"]
    assert isinstance(slug, str) and slug, "Slug is missing or not a string"

    # 4. Post a comment on the article
    comment_body = "This
