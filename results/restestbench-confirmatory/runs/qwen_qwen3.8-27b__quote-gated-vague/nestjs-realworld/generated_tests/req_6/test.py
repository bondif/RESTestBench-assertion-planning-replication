import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def _unique_suffix():
    return uuid.uuid4().hex[:8]


def _register_user(username, email, password):
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"Expected 201 when registering user, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert "user" in data, "Registration response missing 'user' key"
    user = data["user"]
    assert "token" in user, "Registered user response missing 'token'"
    assert "username" in user, "Registered user response missing 'username'"
    return user


def _create_article(token, title, description, body):
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, f"Expected 201 when creating article, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert "slug" in data, "Article creation response missing 'slug'"
    return data


def _follow_user(token, username):
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    assert resp.status_code in (200, 201), f"Expected 200/201 when following user, got {resp.status_code}: {resp.text}"
    return resp.json()


def test_article_feed_only_returns_articles_from_followed_users():
    suffix = _unique_suffix()

    # Create three users: follower, followed_author, non_followed_author
    follower_username = f"follower_{suffix}"
    follower_email = f"follower_{suffix}@example.com"
    follower_password = "password123"

    followed_username = f"followed_{suffix}"
    followed_email = f"followed_{suffix}@example.com"
    followed_password = "password123"

    non_followed_username = f"nonfollowed_{suffix}"
    non_followed_email = f"nonfollowed_{suffix}@example.com"
    non_followed_password = "password123"

    follower_user = _register_user(follower_username, follower_email, follower_password)
    followed_user = _register_user(followed_username, followed_email, followed_password)
    non_followed_user = _register_user(non_followed_username, non_followed_email, non_followed_password)

    follower_token = follower_user["token"]
    followed_token = followed_user["token"]
    non_followed_token = non_followed_user["token"]

    # Follower follows the followed_author
    _follow_user(follower_token, followed_username)

    # Create an article by the followed author
    followed_article = _create_article(
        followed_token,
        title=f"Followed Article {suffix}",
        description="Article from followed user",
        body="Body of followed article",
    )
    followed_slug = followed_article["slug"]

    # Create an article by the non-followed author
    non_followed_article = _create_article(
        non_followed_token,
        title=f"Non-Followed Article {suffix}",
        description="Article from non-followed user",
        body="Body of non-followed article",
    )
    non_followed_slug = non_followed_article["slug"]

    # Fetch the article feed for the follower
    headers = {"Authorization": f"Token {follower_token}"}
    resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers)
    assert resp.status_code == 200, f"Expected 200 for article feed, got {resp.status_code}: {resp.text}"

    data = resp.json()
    assert "articles" in data, "Article feed response missing 'articles' key"
    articles = data["articles"]

    # Verify that the feed contains only articles from followed users
    # Specifically, it should include the followed author's article and exclude the non-followed author's article
    slugs_in_feed = [article["slug"] for article in articles]
    authors_in_feed = [article["author"]["username"] for article in articles]

    # The followed author's article should be present
    assert followed_slug in slugs_in_feed, f"Expected followed article slug '{followed_slug}' to be in feed, but got slugs: {slugs_in_feed}"

    # The non-followed author's article should NOT be present
    assert non_followed_slug not in slugs_in_feed, f"Expected non-followed article slug '{non_followed_slug}' to NOT be in feed, but it was found in slugs: {slugs_in_feed}"

    # Additionally, verify that no article in the feed is authored by the non-followed user
    assert non_followed_username not in authors_in_feed, f"Expected no articles from non-followed user '{non_followed_username}' in feed, but found them in authors: {authors_in_feed}"
