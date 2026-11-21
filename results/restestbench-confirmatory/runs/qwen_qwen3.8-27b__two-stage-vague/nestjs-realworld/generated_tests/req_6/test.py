import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def _unique_suffix():
    return uuid.uuid4().hex[:8]


def _register_user(username, email, password):
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"Registration failed: {resp.status_code} {resp.text}"
    return resp.json()["user"]


def _create_article(token, title, description, body):
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={"article": {"title": title, "description": description, "body": body}},
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code} {resp.text}"
    return resp.json()


def _follow_user(token, username):
    resp = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code in (200, 201), f"Follow failed: {resp.status_code} {resp.text}"
    return resp.json()


def _get_feed(token):
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, f"Feed request failed: {resp.status_code} {resp.text}"
    return resp.json()


def test_article_feed_only_returns_articles_from_followed_users():
    suffix = _unique_suffix()

    # Create three users: follower, followed_author, non_followed_author
    follower = _register_user(
        f"follower_{suffix}",
        f"follower_{suffix}@example.com",
        "password123",
    )
    followed_author = _register_user(
        f"followed_{suffix}",
        f"followed_{suffix}@example.com",
        "password123",
    )
    non_followed_author = _register_user(
        f"nonfollowed_{suffix}",
        f"nonfollowed_{suffix}@example.com",
        "password123",
    )

    follower_token = follower["token"]
    followed_author_token = followed_author["token"]
    non_followed_author_token = non_followed_author["token"]

    # Create an article by the followed author
    followed_article = _create_article(
        followed_author_token,
        f"Followed Article {suffix}",
        "Description",
        "Body",
    )
    followed_slug = followed_article["slug"]

    # Create an article by the non-followed author
    non_followed_article = _create_article(
        non_followed_author_token,
        f"Non-Followed Article {suffix}",
        "Description",
        "Body",
    )
    non_followed_slug = non_followed_article["slug"]

    # Follower follows the followed author
    _follow_user(follower_token, followed_author["username"])

    # Fetch the feed for the follower
    feed = _get_feed(follower_token)
    articles = feed["articles"]

    # Collect slugs and authors from the feed
    feed_slugs = {article["slug"] for article in articles}
    feed_authors = {article["author"]["username"] for article in articles}

    # Assertion 1: The article feed endpoint returns only articles authored by users that the current user is following.
    # Since the follower only follows followed_author, all articles in the feed should be authored by followed_author.
    for article in articles:
        assert article["author"]["username"] == followed_author["username"], (
            f"Feed contains article by non-followed user: {article['author']['username']}"
        )

    # Assertion 2: Articles authored by users that the current user is not following are excluded from the article feed.
    # The non-followed author's article should not be in the feed.
    assert non_followed_slug not in feed_slugs, (
        f"Feed contains article by non-followed user: {non_followed_slug}"
    )

    # Additionally, verify that the followed author's article IS in the feed (structural precondition for the test to be meaningful)
    assert followed_slug in feed_slugs, (
        f"Feed does not contain article by followed user: {followed_slug}"
    )
