import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="function")
def user_token():
    # Register a new user
    register_payload = {
        "user": {
            "username": "multicommentuser1",
            "email": "multicommentuser1@test.com",
            "password": "pass123",
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    reg_resp.raise_for_status()
    token = reg_resp.json()["user"]["token"]
    return token


def test_multi_comment_flow(user_token):
    headers = {"Authorization": f"Token {user_token}"}

    # Create an article
    article_payload = {
        "article": {
            "title": "Multi Comment Article",
            "description": "Testing multiple comments",
            "body": "Content of the article",
            "tagList": [],
        }
    }
    create_article_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=headers
    )
    create_article_resp.raise_for_status()
    slug = create_article_resp.json()["slug"]

    # Add three comments
    comments = ["First comment", "Second comment", "Third comment"]
    for body in comments:
        comment_payload = {"comment": {"body": body}}
        comment_resp = requests.post(
            f"{BASE_URL}/articles/{slug}/comments",
            json=comment_payload,
            headers=headers,
        )
        comment_resp.raise_for_status()

    # Retrieve comments
    get_comments_resp = requests.get(
        f"{BASE_URL}/articles/{slug}/comments", headers=headers
    )
    get_comments_resp.raise_for_status()
    # No explicit assertions are made as per the empty `planned_assertions` list.
