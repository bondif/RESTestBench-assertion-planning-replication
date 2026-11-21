import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    return resp.json()["user"]


def login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    return resp.json()["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    # The response wraps the article fields directly (UnwrappedArticleResponse)
    return resp.json()


def follow_user(token: str, username: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/profiles/{username}/follow",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code in (200, 201), f"Follow failed: {resp.text}"
    return resp.json()["profile"]


def get_feed(token: str) -> dict:
    resp = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, f"Feed fetch failed: {resp.text}"
    return resp.json()


@pytest.fixture(scope="module")
def users():
    # Register users
    user1 = register_user("feeduser1", "feeduser1@test.com", "pass123")
    user2 = register_user("feedauthor1", "feedauthor1@test.com", "pass123")
    user3 = register_user("feedauthor2", "feedauthor2@test.com", "pass123")

    # Login users to obtain tokens
    token1 = login_user(user1["email"], "pass123")
    token2 = login_user(user2["email"], "pass123")
    token3 = login_user(user3["email"], "pass123")

    return {
        "user1": {"info": user1, "token": token1},
        "user2": {"info": user2, "token": token2},
        "user3": {"info": user3, "token": token3},
    }


def test_feed_follow_flow(users):
    # User2 creates an article
    article1 = create_article(
        users["user2"]["token"],
        title="Article By Followed",
        description="desc",
        body="body",
    )
    # User3 creates an article
    article2 = create_article(
        users["user3"]["token"],
        title="Article By Not Followed",
        description="desc",
        body="body",
    )

    # Initial feed for user1 (no follows yet)
    feed_before = get_feed(users["user1"]["token"])
    # No assertions about feed content per the empty planned_assertions list

    # User1 follows user2
    follow_user(users["user1"]["token"], users["user2"]["info"]["username"])

    # Feed after following
    feed_after = get_feed(users["user1"]["token"])
    # No assertions about feed content per the empty planned_assertions list
