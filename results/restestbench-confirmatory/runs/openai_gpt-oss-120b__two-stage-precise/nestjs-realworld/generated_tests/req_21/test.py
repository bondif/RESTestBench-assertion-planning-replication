import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _obtain_token():
    """Register the user; if already exists, fall back to login."""
    user_payload = {
        "user": {
            "username": "fieldsuser1",
            "email": "fieldsuser1@test.com",
            "password": "pass123",
        }
    }

    # Try to register
    reg_resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    if reg_resp.status_code in (200, 201):
        return reg_resp.json()["user"]["token"]

    # If the user already exists, log in instead
    if reg_resp.status_code == 422:
        login_payload = {
            "user": {
                "email": "fieldsuser1@test.com",
                "password": "pass123",
            }
        }
        login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
        login_resp.raise_for_status()
        return login_resp.json()["user"]["token"]

    # Unexpected status – raise an error
    reg_resp.raise_for_status()


def test_article_title_and_description_persistence():
    # -------------------------------------------------
    # 1. Obtain an authentication token for user1
    # -------------------------------------------------
    token = _obtain_token()
    assert isinstance(token, str) and token, "Token must be a non‑empty string"

    auth_headers = {"Authorization": f"Token {token}"}

    # -------------------------------------------------
    # 2. Create an article
    # -------------------------------------------------
    article_payload = {
        "article": {
            "title": "Test Article Title",
            "description": "Test article description content",
            "body": "Placeholder body content",
        }
    }
    create_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=auth_headers
    )
    assert create_resp.status_code in (200, 201), "Article creation failed"
    create_json = create_resp.json()
    # The response schema (UnwrappedArticleResponse) returns the slug at top level
    slug = create_json.get("slug")
    assert isinstance(slug, str) and slug, "Slug must be present in creation response"

    # -------------------------------------------------
    # 3. Retrieve the article by slug
    # -------------------------------------------------
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_resp.status_code == 200, "Fetching article failed"
    article_json = get_resp.json()
    # According to the spec, the article is wrapped in an "article" property
    article = article_json.get("article")
    assert isinstance(article, dict), "Response must contain an 'article' object"

    # -------------------------------------------------
    # 4. Assertions required by the specification
    # -------------------------------------------------
    assert (
        article.get("title") == "Test Article Title"
    ), "GET /api/articles/{slug} returns an article whose title is exactly 'Test Article Title'"
    assert (
        article.get("description") == "Test article description content"
    ), "GET /api/articles/{slug} returns an article whose description is exactly 'Test article description content'"
