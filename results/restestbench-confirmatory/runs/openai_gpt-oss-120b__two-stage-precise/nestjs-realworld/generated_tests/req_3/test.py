import requests

BASE_URL = "http://localhost:3000/api"


def test_create_and_fetch_article():
    # 1. Register a new user
    register_payload = {
        "user": {
            "username": "author1",
            "email": "author1@test.com",
            "password": "pass123"
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    # (no assertions – just ensure the request is made)

    # 2. Log in to obtain an authentication token
    login_payload = {
        "user": {
            "email": "author1@test.com",
            "password": "pass123"
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    token = login_resp.json().get("user", {}).get("token", "")

    # 3. Create a new article (auth required)
    article_payload = {
        "article": {
            "title": "My Test Article",
            "description": "Test description",
            "body": "Article body content",
            "tagList": ["testing", "nestjs"]
        }
    }
    headers = {"Authorization": f"Token {token}"} if token else {}
    create_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)

    # 4. Extract the slug from the creation response
    slug = create_resp.json().get("slug", "")

    # 5. Retrieve the article by slug
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")

    # No explicit assertions are made, as the planned_assertions list is empty.
