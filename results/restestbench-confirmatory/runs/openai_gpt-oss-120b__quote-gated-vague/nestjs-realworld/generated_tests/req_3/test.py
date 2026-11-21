import uuid
import re

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _slugify(title: str) -> str:
    """
    Simple slug generator used by the Conduit API:
    - lower‑case
    - replace any sequence of non‑alphanumeric characters with a single hyphen
    - strip leading/trailing hyphens
    """
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower())
    return slug.strip("-")


@pytest.fixture(scope="module")
def auth_token():
    """Create a new user and return a JWT token for authenticated requests."""
    # unique user data
    uid = uuid.uuid4().hex[:8]
    user_data = {
        "user": {
            "username": f"user_{uid}",
            "email": f"user_{uid}@example.com",
            "password": "Password123!"
        }
    }

    # register
    reg_resp = requests.post(f"{BASE_URL}/users", json=user_data)
    assert reg_resp.status_code == 201, "User registration failed"

    # login
    login_resp = requests.post(f"{BASE_URL}/users/login", json=user_data)
    assert login_resp.status_code in (200, 201), "User login failed"
    token = login_resp.json()["user"]["token"]
    return token


def test_article_creation_generates_slug_and_can_be_retrieved_by_slug(auth_token):
    # --- create article -------------------------------------------------
    title = "My Test Article Title"
    article_payload = {
        "article": {
            "title": title,
            "description": "A short description",
            "body": "The body of the article."
        }
    }
    headers = {"Authorization": f"Token {auth_token}"}
    create_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)

    # The API may return 201 (as per spec) or 200; accept both for robustness
    assert create_resp.status_code in (200, 201), "Article creation failed"

    created_data = create_resp.json()
    # UnwrappedArticleResponse returns fields at top level
    slug = created_data["slug"]

    # --- assert slug generation -----------------------------------------
    expected_slug = _slugify(title)
    assert slug == expected_slug, "Article creation generates slug correctly from title"

    # --- retrieve article by slug ----------------------------------------
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_resp.status_code == 200, "Failed to retrieve article by slug"

    article_data = get_resp.json()["article"]
    assert article_data["slug"] == slug, "Article can be retrieved by slug"
