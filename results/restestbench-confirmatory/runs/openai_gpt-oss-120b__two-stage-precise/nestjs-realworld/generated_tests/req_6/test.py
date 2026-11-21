import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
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
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> dict:
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()["article"]


def follow_user(token: str, username: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/profiles/{username}/follow", headers=headers)
    resp.raise_for_status()
    return resp.json()["profile"]


def get_feed(token: str) -> dict:
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers)
    resp.raise_for_status()
    return resp.json()


def titles_from_feed(feed: dict) -> set:
    return {article["title"] for article in feed.get("articles", [])}


def test_feed_follow_behavior():
    # ------------------------------------------------------------------
    # 1. Register three users
    # ------------------------------------------------------------------
    user1 = register_user(
        username="feeduser1",
        email="feeduser1@test.com",
        password="pass123",
    )
    user2 = register_user(
        username="feedauthor1",
        email="feedauthor1@test.com",
        password="pass123",
    )
    user3 = register_user(
        username="feedauthor2",
        email="feedauthor2@test.com",
        password="pass123",
    )

    # ------------------------------------------------------------------
    # 2. Log them in to obtain JWT tokens
    # ------------------------------------------------------------------
    token1 = login_user(email=user1["email"], password="pass123")
    token2 = login_user(email=user2["email"], password="pass123")
    token3 = login_user(email=user3["email"], password="pass123")

    # ------------------------------------------------------------------
    # 3. User2 creates an article "Article By Followed"
    # ------------------------------------------------------------------
    create_article(
        token=token2,
        title="Article By Followed",
        description="desc",
        body="body",
    )

    # ------------------------------------------------------------------
    # 4. User3 creates an article "Article By Not Followed"
    # ------------------------------------------------------------------
    create_article(
        token=token3,
        title="Article By Not Followed",
        description="desc",
        body="body",
    )

    # ------------------------------------------------------------------
    # 5. User1 fetches feed – should be empty (articlesCount == 0)
    # ------------------------------------------------------------------
    feed_before = get_feed(token1)
    assert feed_before["articlesCount"] == 0, "Expected no articles before following anyone"

    # ------------------------------------------------------------------
    # 6. User1 follows User2
    # ------------------------------------------------------------------
    follow_user(token=token1, username="feedauthor1")

    # ------------------------------------------------------------------
    # 7. User1 fetches feed again – should contain exactly one article
    # ------------------------------------------------------------------
    feed_after = get_feed(token1)
    assert feed_after["articlesCount"] == 1, "Expected one article after following user2"

    # ------------------------------------------------------------------
    # 8. Verify the feed contains the followed article and not the other
    # ------------------------------------------------------------------
    titles = titles_from_feed(feed_after)
    assert "Article By Followed" in titles, "Feed should contain the followed author's article"
    assert "Article By Not Followed" not in titles, "Feed should not contain unfollowed author's article"
