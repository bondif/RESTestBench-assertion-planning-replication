import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_token():
    # Register a new user
    register_payload = {
        "user": {
            "username": "fieldsuser1",
            "email": "fieldsuser1@test.com",
            "password": "pass123"
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code == 201, f"User registration failed: {reg_resp.text}"

    # Log in to obtain a JWT token
    login_payload = {
        "user": {
            "email": "fieldsuser1@test.com",
            "password": "pass123"
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["user"]["token"]
    return token


def test_create_and_get_article(user_token):
    # Create an article
    article_payload = {
        "article": {
            "title": "Test Article Title",
            "description": "Test article description content",
            "body": "Body of the test article"
        }
    }
    headers = {"Authorization": f"Token {user_token}"}
    create_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_resp.status_code in (200, 201), f"Article creation failed: {create_resp.text}"
    create_data = create_resp.json()
    # The slug may be returned directly (UnwrappedArticleResponse) or inside a wrapper;
    # handle both possibilities.
    slug = create_data.get("slug") or create_data.get("article", {}).get("slug")
    assert slug, "Slug not found in article creation response"

    # Retrieve the article by slug
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_resp.status_code == 200, f"Fetching article failed: {get_resp.text}"
    # No further assertions per the empty planned_assertions list
