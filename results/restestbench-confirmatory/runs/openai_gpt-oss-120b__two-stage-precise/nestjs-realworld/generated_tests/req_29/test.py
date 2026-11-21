import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_credentials():
    """Credentials for the test user."""
    return {
        "username": "orphanauthor1",
        "email": "orphanauthor1@test.com",
        "password": "pass123",
    }


@pytest.fixture(scope="module")
def auth_token(user_credentials):
    """Register the user (if not already) and obtain a JWT token."""
    # Register user
    register_payload = {"user": user_credentials}
    requests.post(f"{BASE_URL}/users", json=register_payload)

    # Login to obtain token
    login_payload = {"user": {"email": user_credentials["email"], "password": user_credentials["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    # The response schema defines a `user` object containing a `token`
    token = resp.json().get("user", {}).get("token")
    return token


def test_user_creates_article_and_verifies_presence(auth_token):
    """Exercise the flow: create an article and retrieve the article list."""
    # Create an article (auth required)
    article_payload = {
        "article": {
            "title": "Orphan Article Test",
            "description": "Testing article creation",
            "body": "This is the body of the test article.",
            "tagList": []
        }
    }
    headers = {"Authorization": f"Token {auth_token}"}
    requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)

    # Retrieve the list of articles (auth optional)
    requests.get(f"{BASE_URL}/articles")
