import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Create a new user and return the credentials."""
    username = f"user_{uuid.uuid4().hex[:8]}"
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
    resp.raise_for_status()
    return {"email": email, "password": password}


def _login_user(creds):
    """Log in with the given credentials and return the JWT token."""
    payload = {"user": {"email": creds["email"], "password": creds["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    data = resp.json()
    return data["user"]["token"]


@pytest.mark.parametrize("limit, offset", [(5, 0), (5, 2)])
def test_feed_pagination(limit, offset):
    """
    Verify that the GET /articles/feed endpoint respects the ``limit`` and ``offset``
    query parameters and that the ``articlesCount`` field reflects the total number
    of feed articles independent of pagination.
    """
    # ----- Arrange -----------------------------------------------------------
    # 1. Register and log in a fresh user (required for the protected feed endpoint)
    creds = _register_user()
    token = _login_user(creds)
    headers = {"Authorization": f"Token {token}"}

    # 2. Helper to fetch the feed with arbitrary query parameters
    def fetch_feed(params):
        resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers, params=params)
        resp.raise_for_status()
        return resp.json()

    # ----- Act ----------------------------------------------------------------
    # Fetch the full feed without pagination (default limit)
    full_feed = fetch_feed({})
    full_articles = full_feed.get("articles", [])
    full_count = full_feed.get("articlesCount")

    # Fetch the feed with the requested limit/offset
    paged_feed = fetch_feed({"limit": limit, "offset": offset})
    paged_articles = paged_feed.get("articles", [])
    paged_count = paged_feed.get("articlesCount")

    # ----- Assert -------------------------------------------------------------
    # 1. ``limit`` claim – the number of returned articles does not exceed the limit
    assert len(paged_articles) <= limit, (
        f"Expected at most {limit} articles, got {len(paged_articles)}"
    )

    # 2. ``offset`` claim – the first ``offset`` items are omitted
    #    Compare the paged result with the slice of the full result.
    expected_slice = full_articles[offset : offset + len(paged_articles)]
    assert paged_articles == expected_slice, (
        f"Articles after applying offset={offset} do not match expected slice."
    )

    # 3. ``articlesCount`` claim – the count reflects the total number of feed items
    #    and is independent of pagination parameters.
    assert isinstance(full_count, int) and full_count >= 0
    assert isinstance(paged_count, int) and paged_count >= 0
    assert full_count == paged_count, (
        "articlesCount should be identical regardless of limit/offset."
    )
    # The count should be at least the number of articles returned in any page.
    assert full_count >= len(paged_articles), (
        "articlesCount should be >= number of articles in the paged response."
    )
