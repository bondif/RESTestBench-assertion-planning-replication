import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_token():
    # Register a new user
    register_payload = {
        "user": {
            "username": "deleteuser1",
            "email": "deleteuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    # Extract the JWT token from the response
    token = resp.json().get("user", {}).get("token")
    return token


def test_create_retrieve_delete_article(user_token):
    auth_headers = {"Authorization": f"Token {user_token}"}

    # Create an article
    article_payload = {
        "article": {
            "title": "Article To Delete",
            "description": "Article description",
            "body": "Article body content"
        }
    }
    create_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=auth_headers
    )
    slug = create_resp.json().get("slug")

    # Retrieve the article
    requests.get(f"{BASE_URL}/articles/{slug}")

    # Delete the article
    requests.delete(f"{BASE_URL}/articles/{slug}", headers=auth_headers)

    # Attempt to retrieve the deleted article
    requests.get(f"{BASE_URL}/articles/{slug}")
