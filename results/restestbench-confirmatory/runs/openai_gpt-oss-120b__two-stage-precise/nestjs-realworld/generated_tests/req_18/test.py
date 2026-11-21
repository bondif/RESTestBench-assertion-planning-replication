import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def auth_token():
    # Register a new user
    register_payload = {
        "user": {
            "username": "taglistuser1",
            "email": "taglistuser1@test.com",
            "password": "pass123",
        }
    }
    requests.post(f"{BASE_URL}/users", json=register_payload)

    # Log in to obtain a JWT token
    login_payload = {
        "user": {
            "email": "taglistuser1@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    return resp.json()["user"]["token"]


def test_taglist_handling(auth_token):
    headers = {"Authorization": f"Token {auth_token}"}

    # ---- Create first article with a populated tagList ----
    article1_payload = {
        "article": {
            "title": "Multi Tag Article",
            "description": "Test article with tags",
            "body": "Content of the article",
            "tagList": ["tag1", "tag2", "tag3"],
        }
    }
    resp1 = requests.post(f"{BASE_URL}/articles", json=article1_payload, headers=headers)
    slug1 = resp1.json()["slug"]

    # Retrieve the first article
    requests.get(f"{BASE_URL}/articles/{slug1}")

    # ---- Create second article with an empty tagList ----
    article2_payload = {
        "article": {
            "title": "Empty Tag Article",
            "description": "Test article with empty tags",
            "body": "Content of the second article",
            "tagList": [],
        }
    }
    resp2 = requests.post(f"{BASE_URL}/articles", json=article2_payload, headers=headers)
    slug2 = resp2.json()["slug"]

    # Retrieve the second article
    requests.get(f"{BASE_URL}/articles/{slug2}")
