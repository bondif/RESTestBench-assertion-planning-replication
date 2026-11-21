import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_token():
    # Register the user
    register_payload = {
        "user": {
            "username": "author1",
            "email": "author1@test.com",
            "password": "pass123",
        }
    }
    requests.post(f"{BASE_URL}/users", json=register_payload)

    # Log in to obtain a JWT token
    login_payload = {
        "user": {
            "email": "author1@test.com",
            "password": "pass123",
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    return login_resp.json()["user"]["token"]


def test_create_and_retrieve_article(user_token):
    # Create an article
    article_payload = {
        "article": {
            "title": "My Test Article",
            "description": "Test description",
            "body": "Article body content",
            "tagList": ["testing", "nestjs"],
        }
    }
    headers = {"Authorization": f"Token {user_token}"}
    create_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)

    # Extract the slug from the creation response
    slug = create_resp.json()["slug"]

    # Retrieve the article by slug
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")

    # No explicit assertions are made; the test simply exercises the workflow.
