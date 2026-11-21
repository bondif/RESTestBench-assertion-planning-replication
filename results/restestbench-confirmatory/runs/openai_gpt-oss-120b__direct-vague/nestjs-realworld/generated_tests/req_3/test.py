```python
import re
import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _slugify(title: str) -> str:
    """
    Simple slugify implementation matching the typical RealWorld Conduit behaviour:
    - lower‑case
    - replace any sequence of non‑alphanumeric characters with a single hyphen
    - strip leading/trailing hyphens
    """
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower())
    return slug.strip("-")


@pytest.mark.parametrize("title", ["My Test Article! With Special *Chars*"])
def test_article_slug_creation_and_retrieval(title):
    # ----------------------------------------------------------------------
    # 1. Register a fresh user (avoid collisions with random suffixes)
    # ----------------------------------------------------------------------
    unique_suffix = uuid.uuid4().hex[:8]
    register_payload = {
        "user": {
            "username": f"testuser_{unique_suffix}",
            "email": f"{unique_suffix}@example.com",
            "password": "Password123!",
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code == 201, f"User registration failed: {reg_resp.text}"
    reg_data = reg_resp.json()
    assert "user" in reg_data, "Response missing 'user' wrapper"
    user = reg_data["user"]
    assert isinstance(user.get("token"), str), "Token not returned on registration"
    token = user["token"]

    # ----------------------------------------------------------------------
    # 2. Create an article with the given title
    # ----------------------------------------------------------------------
    expected_slug = _slugify(title)
    article_payload = {
        "article": {
            "title": title,
            "description": "Test description",
            "body": "Test body content",
        }
    }
    headers = {"Authorization": f"Token {token}"}
    create_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_resp.status_code in (200, 201), f"Article creation failed: {create_resp.text}"
    create_data = create_resp.json()

    # UnwrappedArticleResponse – fields are at the top level
    for field in ("slug", "title", "description", "body"):
        assert field in create_data, f"Missing field '{field}' in article creation response"

    assert isinstance(create_data["slug"], str), "Slug is not a string"
    assert create_data["slug"] == expected_slug, f"Slug mismatch: expected '{expected_slug}', got '{create_data['slug']}'"
    assert create_data["title"] == title, "Title in response does not match request"

    # ----------------------------------------------------------------------
    # 3. Retrieve the article by its slug
    # ----------------------------------------------------------------------
    get_resp = requests.get(f"{BASE_URL}/articles/{expected_slug}")
    assert get_resp.status_code == 200, f"Fetching article by slug failed: {get_resp.text}"
    get_data = get_resp.json()
    assert "article" in get_data, "Response missing 'article' wrapper"
    article = get_data["article"]

    # Verify key fields
    assert article.get("slug") == expected_slug, "Retrieved slug does not match expected"
    assert article.get("title") == title, "Retrieved title does not match original"
    assert isinstance(article.get("created"), str), "Created timestamp missing or not a string"
    assert isinstance(article.get("updated"), str), "Updated timestamp missing or not a string"

    # ----------------------------------------------------------------------
    # 4. Clean‑up: delete the article (optional but keeps test idempotent)
    # ----------------------------------------------------------------------
    del_resp = requests.delete(f"{BASE_URL}/articles/{expected_slug}", headers=headers)
    assert del
