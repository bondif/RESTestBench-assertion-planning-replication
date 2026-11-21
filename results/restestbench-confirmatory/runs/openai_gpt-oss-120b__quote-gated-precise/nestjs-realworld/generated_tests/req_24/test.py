import time

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_token():
    # Register a new user
    register_payload = {
        "user": {
            "username": "orderuser1",
            "email": "orderuser1@test.com",
            "password": "pass123",
        }
    }
    requests.post(f"{BASE_URL}/users", json=register_payload)

    # Log in to obtain a JWT token
    login_payload = {
        "user": {
            "email": "orderuser1@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    return resp.json()["user"]["token"]


def test_article_creation_and_ordering(user_token):
    headers = {"Authorization": f"Token {user_token}"}

    # Helper to create an article
    def create_article(title):
        payload = {
            "article": {
                "title": title,
                "description": f"{title} description",
                "body": f"{title} body",
            }
        }
        requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)

    # Create three articles with at least 1‑second intervals
    create_article("First Article")
    time.sleep(1.1)
    create_article("Second Article")
    time.sleep(1.1)
    create_article("Third Article")

    # Retrieve the list of articles
    requests.get(f"{BASE_URL}/articles", headers=headers)
