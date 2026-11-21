```python
import pytest
import requests
import json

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


def follow_user(follower_token: str, username_to_follow: str):
    headers = {"Authorization": f"Token {follower_token}"}
    resp = requests.post(f"{BASE_URL}/profiles/{username_to_follow}/follow", headers=headers)
    resp.raise_for_status()
    return resp.json()


def create_article(author_token: str, title: str, description: str = "desc", body: str = "body"):
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    headers = {"Authorization": f"Token {author_token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()


def get_feed(user_token: str, limit: int, offset: int = 0):
    headers = {"Authorization": f"Token {user_token}"}
    params = {"limit": limit, "offset": offset}
    resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers, params=params)
    resp.raise_for_status()
    return resp.json()


def test_feed_pagination():
    # Register two users
    user1 = register_user(
        username="feedpageuser1",
        email="feedpageuser1@test.com",
        password="pass123",
    )
    user2 = register_user(
        username="feedpageauthor1",
        email="feedpageauthor1@test.com",
        password="pass123",
    )

    # Log them in to obtain JWT tokens
    token1 = login_user(email=user1["email"], password="pass123")
    token2 = login_user(email=user2["email"], password="pass123")

    # User1 follows User2
    follow_user(follower_token=token1, username_to_follow=user2["username"])

    # User2 creates 5 articles
    for i in range(1, 6):
        create_article(
            author_token=token2,
            title=f"Article {i}",
            description=f"Description for article {i}",
            body=f"Body content for article {i}",
        )

    # User1 fetches first page of the feed (limit=2)
    feed_page_1 = get_feed(user_token=token1, limit=2, offset=0)

    #
