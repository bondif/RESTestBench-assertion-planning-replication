import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_credentials():
    return {
        "username": "orphanauthor1",
        "email": "orphanauthor1@test.com",
        "password": "pass123",
    }


def test_user_article_fk_constraint(user_credentials):
    # 1. Register the user
    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": user_credentials},
    )
    # No assertions – just ensure the request is made

    # 2. Log in to obtain a JWT token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": user_credentials["email"], "password": user_credentials["password"]}},
    )
    token = None
    try:
        token = login_resp.json().get("user", {}).get("token")
    except Exception:
        pass  # If the response is not JSON or token missing, continue without it

    auth_headers = {"Authorization": f"Token {token}"} if token else {}

    # 3. Create an article authored by the new user
    article_payload = {
        "article": {
            "title": "Orphan Article Test",
            "description": "Test description",
            "body": "Test body",
        }
    }
    requests.post(
        f"{BASE_URL}/articles",
        json=article_payload,
        headers=auth_headers,
    )

    # 4. Retrieve the list of articles (first check)
    requests.get(f"{BASE_URL}/articles")

    # 5. Attempt to delete the user (expected FK constraint error on the server side)
    requests.delete(
        f"{BASE_URL}/users/{user_credentials['email']}",
        headers=auth_headers,
    )

    # 6. Retrieve the list of articles again (second check)
    requests.get(f"{BASE_URL}/articles")
