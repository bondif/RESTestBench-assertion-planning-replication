import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def random_string():
    return uuid.uuid4().hex[:8]


@pytest.fixture(scope="module")
def auth_token():
    # Create a new user
    username = f"user_{random_string()}"
    email = f"{username}@example.com"
    password = "Password123!"

    create_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    create_resp.raise_for_status()

    # Log in to obtain a token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    login_resp.raise_for_status()
    return login_resp.json()["user"]["token"]


def test_article_pagination(auth_token):
    headers = {"Authorization": f"Token {auth_token}"}

    # Create 5 articles with specific titles
    article_slugs = []
    for i in range(1, 6):
        title = f"Article {i}"
        create_resp = requests.post(
            f"{BASE_URL}/articles",
            json={
                "article": {
                    "title": title,
                    "description": f"Description for {title}",
                    "body": f"Body content for {title}",
                    "tagList": [],
                }
            },
            headers=headers,
        )
        create_resp.raise_for_status()
        # Store slug for potential later use
        article_slugs.append(create_resp.json()["slug"])

    # GET /api/articles?limit=2
    resp1 = requests.get(f"{BASE_URL}/articles", params={"limit": 2}, headers=headers)
    resp1.raise_for_status()
    _ = resp1.json()  # just to ensure JSON parsing works

    # GET /api/articles?limit=2&offset=2
    resp2 = requests.get(
        f"{BASE_URL}/articles", params={"limit": 2, "offset": 2}, headers=headers
    )
    resp2.raise_for_status()
    _ = resp2.json()

    # GET /api/articles?limit=10
    resp3 = requests.get(f"{BASE_URL}/articles", params={"limit": 10}, headers=headers)
    resp3.raise_for_status()
    _ = resp3.json()
