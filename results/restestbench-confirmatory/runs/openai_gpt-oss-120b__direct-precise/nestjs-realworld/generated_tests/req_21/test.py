import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_article_title_and_description_persistence():
    # ---------- 1. Register user ----------
    register_payload = {
        "user": {
            "username": "fieldsuser1",
            "email": "fieldsuser1@test.com",
            "password": "pass123"
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code == 201, f"User registration failed: {reg_resp.text}"
    reg_json = reg_resp.json()
    assert "user" in reg_json, "Response missing 'user' key"
    user_data = reg_json["user"]
    for field in ("email", "username", "token"):
        assert field in user_data, f"Registered user missing '{field}'"
    token = user_data["token"]
    assert isinstance(token, str) and token, "Invalid token received"

    # ---------- 2. Create article ----------
    article_payload = {
        "article": {
            "title": "Test Article Title",
            "description": "Test article description content",
            "body": "Body content for testing purposes."
        }
    }
    headers = {"Authorization": f"Token {token}"}
    create_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.text}"
    create_json = create_resp.json()
    # UnwrappedArticleResponse returns fields directly, not under 'article'
    for field in ("slug", "title", "description"):
        assert field in create_json, f"Create response missing '{field}'"
    slug = create_json["slug"]
    assert isinstance(slug, str) and slug, "Invalid slug received"

    # ---------- 3. Retrieve article ----------
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_resp.status_code == 200, f"Fetching article failed: {get_resp.text}"
    get_json = get_resp.json()
    assert "article" in get_json, "GET article response missing 'article' wrapper"
    article = get_json["article"]
    # Verify title and description exactly match what was sent
    assert "title" in article, "Article missing 'title'"
    assert "description" in article, "Article missing 'description'"
    assert article["title"] == "Test Article Title", "Title does not match expected value"
    assert article["description"] == "Test article description content", "Description does not match expected value"
    # Additional type checks
    assert isinstance(article["title"], str), "Title is not a string"
    assert isinstance(article["description"], str), "Description is not a string"
