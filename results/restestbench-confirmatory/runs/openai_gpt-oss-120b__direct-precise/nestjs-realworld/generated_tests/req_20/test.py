import re
import requests
import pytest

BASE_URL = "http://localhost:3000/api"
REGISTER_URL = f"{BASE_URL}/users"
LOGIN_URL = f"{BASE_URL}/users/login"
CREATE_ARTICLE_URL = f"{BASE_URL}/articles"

USERNAME = "sluguser1"
EMAIL = "sluguser1@test.com"
PASSWORD = "pass123"
TITLE = "Duplicate Title Article"
DESCRIPTION = "Test description"
BODY = "Test body content"
EXPECTED_PREFIX = "duplicate-title-article-"


def _obtain_token() -> str:
    """Register the user if possible, otherwise log in and return a JWT token."""
    # Attempt registration
    reg_payload = {
        "user": {
            "username": USERNAME,
            "email": EMAIL,
            "password": PASSWORD,
        }
    }
    reg_resp = requests.post(REGISTER_URL, json=reg_payload)
    if reg_resp.status_code == 201:
        return reg_resp.json()["user"]["token"]
    # If already exists (422) fall back to login
    if reg_resp.status_code == 422:
        login_payload = {"user": {"email": EMAIL, "password": PASSWORD}}
        login_resp = requests.post(LOGIN_URL, json=login_payload)
        assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.text}"
        return login_resp.json()["user"]["token"]
    # Unexpected status
    pytest.fail(f"Unexpected registration response: {reg_resp.status_code} {reg_resp.text}")


def _create_article(token: str) -> dict:
    """Create an article with the duplicated title and return the JSON response."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": TITLE,
            "description": DESCRIPTION,
            "body": BODY,
            "tagList": [],
        }
    }
    resp = requests.post(CREATE_ARTICLE_URL, json=payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code} {resp.text}"
    data = resp.json()
    # Verify expected keys exist
    for key in ("id", "slug", "title", "description", "body", "tagList", "created", "updated", "favoriteCount"):
        assert key in data, f"Missing '{key}' in article response"
    return data


def test_duplicate_article_slugs():
    token = _obtain_token()

    # Create first article
    article1 = _create_article(token)
    slug1 = article1["slug"]
    assert isinstance(slug1, str), "Slug of first article is not a string"
    assert slug1.startswith(EXPECTED_PREFIX), f"First slug '{slug1}' does not start with expected prefix"

    # Create second article with the same title
    article2 = _create_article(token)
    slug2 = article2["slug"]
    assert isinstance(slug2, str), "Slug of second article is not a string"
    assert slug2.startswith(EXPECTED_PREFIX), f"Second slug '{slug2}' does not start with expected prefix"

    # Ensure the two slugs are different
    assert slug1 != slug2, f"Slugs are identical ('{slug1}'), expected unique suffixes"

    # Optional: verify the suffix part looks like a random token (alphanumeric)
    suffix_pattern = re.compile(rf"^{re.escape(EXPECTED_PREFIX)}[a-z0-9]+$")
    assert suffix_pattern.match(slug1), f"First slug '{slug1}' does not match expected pattern"
    assert suffix_pattern.match(slug2), f"Second slug '{slug2}' does not match expected pattern"
