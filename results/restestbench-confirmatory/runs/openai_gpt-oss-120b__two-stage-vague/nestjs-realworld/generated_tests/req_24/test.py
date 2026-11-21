```python
import uuid
import time
from datetime import datetime

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _iso_to_dt(iso_str: str) -> datetime:
    """Convert ISO‑8601 string (with optional trailing Z) to a datetime object."""
    if iso_str.endswith("Z"):
        iso_str = iso_str[:-1] + "+00:00"
    return datetime.fromisoformat(iso_str)


def _is_descending(dates):
    """Return True if the list of datetime objects is in descending order."""
    return all(earlier >= later for earlier, later in zip(dates, dates[1:]))


@pytest.fixture(scope="module")
def auth_token():
    """Create a user, log in and return a JWT token for authenticated requests."""
    # unique credentials
    uid = uuid.uuid4().hex
    user_data = {
        "user": {
            "username": f"user_{uid}",
            "email": f"{uid}@example.com",
            "password": "Password123!"
        }
    }

    # register
    reg_resp = requests.post(f"{BASE_URL}/users", json=user_data)
    assert reg_resp.status_code in (200, 201)

    # login
    login_resp = requests.post(f"{BASE_URL}/users/login", json=user_data)
    assert login_resp.status_code == 200
    token = login_resp.json()["user"]["token"]
    return token


@pytest.fixture(scope="module")
def created_articles(auth_token):
    """Create two articles (spaced by a short delay) and return their slugs."""
    headers = {"Authorization": f"Token {auth_token}"}
    articles = []
    for i in range(2):
        article_payload = {
            "article": {
                "title": f"Test Article {i} {uuid.uuid4().hex}",
                "description": "Test description",
                "body": "Test body",
                "tagList": ["test"]
            }
        }
        resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
        assert resp.status_code in (200, 201)
        slug = resp.json()["slug"]
        articles.append(slug)
        # ensure a different timestamp
        time.sleep(1)
    return articles


def test_articles_global_sorted_descending(created_articles):
    """GET /articles should return articles sorted by `created` descending."""
    resp = requests.get(f"{BASE_URL}/articles")
    assert resp.status_code == 200
    data = resp.json()
    assert "articles" in data
    created_dates = [_iso_to_dt(a["created"]) for a in data["articles"]]
    assert _is_descending(created_dates)


def test_articles_feed_sorted
