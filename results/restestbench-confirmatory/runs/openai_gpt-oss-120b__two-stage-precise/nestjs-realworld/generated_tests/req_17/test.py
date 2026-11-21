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
    return resp.json()


def login_user(email: str, password: str) -> str:
    payload = {
        "user": {
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    data = resp.json()
    return data["user"]["token"]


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
    return resp.json()


def get_articles_by_author(author: str) -> dict:
    params = {"author": author}
    resp = requests.get(f"{BASE_URL}/articles", params=params)
    return resp.json()


def test_author_article_relationship():
    # Create two users
    register_user(
        username="articleauthor1",
        email="articleauthor1@test.com",
        password="pass123",
    )
    register_user(
        username="articleauthor2",
        email="articleauthor2@test.com",
        password="pass123",
    )

    # Log in both users to obtain tokens
    token1 = login_user(email="articleauthor1@test.com", password="pass123")
    token2 = login_user(email="articleauthor2@test.com", password="pass123")

    # Each user creates an article
    create_article(
        token=token1,
        title="User1 Article",
        description="Desc 1",
        body="Body 1",
    )
    create_article(
        token=token2,
        title="User2 Article",
        description="Desc 2",
        body="Body 2",
    )

    # Retrieve articles filtered by each author
    get_articles_by_author(author="articleauthor1")
    get_articles_by_author(author="articleauthor2")
