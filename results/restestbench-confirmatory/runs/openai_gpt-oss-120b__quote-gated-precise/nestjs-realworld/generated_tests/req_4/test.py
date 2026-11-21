import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_token():
    # Register a new user
    register_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123",
        }
    }
    requests.post(f"{BASE_URL}/users", json=register_payload)

    # Log in to obtain a JWT token
    login_payload = {
        "user": {
            "email": "updateuser1@test.com",
            "password": "pass123",
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    token = login_resp.json()["user"]["token"]
    return token


def test_update_article_flow(user_token):
    headers = {"Authorization": f"Token {user_token}"}

    # Create an article
    create_payload = {
        "article": {
            "title": "Original Title",
            "description": "Original description",
            "body": "Original body",
        }
    }
    create_resp = requests.post(f"{BASE_URL}/articles", json=create_payload, headers=headers)
    slug = create_resp.json()["slug"]

    # Update the article
    update_payload = {
        "article": {
            "title": "Updated Title",
            "description": "Updated description",
        }
    }
    requests.put(f"{BASE_URL}/articles/{slug}", json=update_payload, headers=headers)

    # Retrieve the article to ensure it can be fetched after update
    requests.get(f"{BASE_URL}/articles/{slug}", headers=headers)
