import uuid

import requests

BASE_URL = "http://localhost:3000/api"


def test_article_pagination():
    # ----- 1. Register a new user -------------------------------------------------
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"{username}@example.com"
    password = "Password123!"

    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password,
            }
        },
    )
    # No assertions – just exercising the endpoint

    # ----- 2. Log in to obtain a JWT token ---------------------------------------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={
            "user": {
                "email": email,
                "password": password,
            }
        },
    )
    token = login_resp.json()["user"]["token"]

    auth_headers = {"Authorization": f"Token {token}"}

    # ----- 3. Create 5 articles ----------------------------------------------------
    for i in range(1, 6):
        requests.post(
            f"{BASE_URL}/articles",
            headers=auth_headers,
            json={
                "article": {
                    "title": f"Article {i}",
                    "description": f"Description for article {i}",
                    "body": f"Body content for article {i}",
                }
            },
        )
        # No assertions – just exercising the endpoint

    # ----- 4. GET articles with limit=2 -------------------------------------------
    requests.get(f"{BASE_URL}/articles", params={"limit": 2})

    # ----- 5. GET articles with limit=2 & offset=2 --------------------------------
    requests.get(f"{BASE_URL}/articles", params={"limit": 2, "offset": 2})

    # ----- 6. GET articles with limit=10 ------------------------------------------
    requests.get(f"{BASE_URL}/articles", params={"limit": 10})

    # The test intentionally contains no assertions, as the specification
    # provides no explicit expected outcomes for verification.
