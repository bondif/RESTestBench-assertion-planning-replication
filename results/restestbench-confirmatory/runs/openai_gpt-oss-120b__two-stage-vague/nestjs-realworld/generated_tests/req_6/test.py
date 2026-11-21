```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_username():
    return f"user_{uuid.uuid4().hex[:8]}"


def register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]


def login_user(email: str, password: str) -> str:
    """Login and return the JWT token string."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def create_article(token: str, title: str, description: str, body: str, tag_list=None) -> dict:
    """Create an article and return the parsed JSON response (unwrapped)."""
    if tag_list is None:
        tag_list = []
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": tag_list,
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()


def follow_user(token: str, username_to_follow: str) -> dict:
    """Follow a user and return the profile response."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/profiles/{username_to_follow}/follow", headers=headers)
    resp.raise_for_status()
    return resp.json()["profile"]


def get_feed(token: str, limit: int = 20, offset: int = 0) -> dict:
    """Retrieve the authenticated user's feed."""
    headers = {"Authorization": f"Token {token}"}
    params = {"limit": limit, "offset": offset}
    resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers, params=params)
    resp.raise_for_status()
    return resp.json()


@pytest.mark.parametrize(
    "follower_creates_follow, expect_in_feed",
    [
        (False, False),  # not following -> article should NOT be in feed
        (True, True),    # following -> article SHOULD be in feed
    ],
)
def test_articles_feed_respects_follow_relationship(follower_creates_follow, expect_in_feed):
    """
    Verify that the /articles/feed endpoint returns only articles authored by users
    that the authenticated user follows.
    """

    # ----------------------------------------------------------------------
    # Setup: create two distinct users (follower and author) and obtain tokens
    # ----------------------------------------------------------------------
    follower_username = _random_username()
    author_username = _random_username()
    password = "Password123!"

    follower = register_user(
        username=follower_username,
        email=f"{follower_username}@example.com",
        password=password,
    )
    author = register_user(
        username=author_username,
        email=f"{author_username}@example.com",
        password=password,
    )

    follower_token = login_user(email=follower["email"], password=password)
    author_token = login_user(email=author["email"], password=password)

    # ----------------------------------------------------------------------
    # Author creates a single article
    # ----------------------------------------------------------------------
    article_title = f"Test Article {uuid.uuid4().hex[:6]}"
    article = create_article(
        token=author_token,
        title=article_title,
        description="Test description",
        body="Test body",
    )
    article_slug = article["slug"]

    # ----------------------------------------------------------------------
    # Optionally make the follower follow the author
    # ----------------------------------------------------------------------
    if follower_creates_follow:
        follow_user(token=follower_token, username_to_follow=author_username)

    # ----------------------------------------------------------------------
    # Retrieve the feed for the follower and perform assertions
    # ----------------------------------------------------------------------
    feed = get_feed(token=follower_token)
    articles = feed.get("articles", [])

    # Claim: The feed contains only articles whose authors are followed.
    # We assert that the presence/absence of the created article matches the follow state.
    slugs_in_feed = {a["slug"] for a in articles}
    if expect_in_feed:
        assert article_slug in slugs_in_feed, (
            f"Expected article slug '{article_slug}' to appear in feed after following author "
            f"'{author_username}', but it was missing."
        )
    else:
        assert article_slug not in slugs_in_feed, (
            f"Did not expect article
