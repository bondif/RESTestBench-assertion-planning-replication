import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> requests.Response:
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    return requests.post(f"{BASE_URL}/users", json=payload)


def login_user(email: str, password: str) -> str:
    payload = {
        "user": {
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> dict:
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


def get_articles_by_author(author: str) -> requests.Response:
    params = {"author": author}
    return requests.get(f"{BASE_URL}/articles", params=params)


def test_author_article_relationship():
    # Register two users
    reg1 = register_user("articleauthor1", "articleauthor1@test.com", "pass123")
    assert reg1.status_code == 201

    reg2 = register_user("articleauthor2", "articleauthor2@test.com", "pass123")
    assert reg2.status_code == 201

    # Log them in to obtain tokens
    token1 = login_user("articleauthor1@test.com", "pass123")
    token2 = login_user("articleauthor2@test.com", "pass123")

    # User1 creates an article
    article1 = create_article(
        token1,
        title="User1 Article",
        description="desc 1",
        body="body 1",
    )
    assert "slug" in article1

    # User2 creates an article
    article2 = create_article(
        token2,
        title="User2 Article",
        description="desc 2",
        body="body 2",
    )
    assert "slug" in article2

    # Retrieve articles authored by user1
    resp1 = get_articles_by_author("articleauthor1")
    assert resp1.status_code == 200

    # Retrieve articles authored by user2
    resp2 = get_articles_by_author("articleauthor2")
    assert resp2.status_code == 200
