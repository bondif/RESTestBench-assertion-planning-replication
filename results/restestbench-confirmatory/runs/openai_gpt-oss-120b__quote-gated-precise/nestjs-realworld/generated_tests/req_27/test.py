import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    resp.raise_for_status()
    return resp.json()


def login_user(email: str, password: str) -> str:
    """Log in a user and return the JWT token string."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    data = resp.json()
    return data["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> dict:
    """Create an article using the supplied auth token."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()


def get_feed(token: str) -> dict:
    """Retrieve the authenticated user's feed."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(f"{BASE_URL}/articles/feed", headers=headers)
    resp.raise_for_status()
    return resp.json()


def test_empty_feed_when_user_follows_no_one():
    # Create user1 (the follower) and user2 (the author)
    user1 = register_user(
        username="emptyfeeduser1",
        email="emptyfeeduser1@test.com",
        password="pass123",
    )
    user2 = register_user(
        username="emptyfeedauthor1",
        email="emptyfeedauthor1@test.com",
        password="pass123",
    )

    # Log in both users to obtain JWT tokens
    token_user1 = login_user(email="emptyfeeduser1@test.com", password="pass123")
    token_user2 = login_user(email="emptyfeedauthor1@test.com", password="pass123")

    # User2 creates an article
    create_article(
        token=token_user2,
        title="Article by User2",
        description="Description for article by User2",
        body="Body of the article by User2",
    )

    # User1 (who follows nobody) fetches their feed
    feed = get_feed(token=token_user1)

    # No explicit assertions are made because the planned_assertions list is empty.
    # The test simply exercises the relevant operations.
    # The following lines are optional and only serve to avoid "unused variable" warnings.
    _ = feed  # noqa: F841
