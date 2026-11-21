import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_token():
    """Register a new user and return the authentication token."""
    payload = {
        "user": {
            "username": "multicommentuser1",
            "email": "multicommentuser1@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # The API returns a wrapped user object; extract the token.
    return resp.json()["user"]["token"]


def test_multi_comment_flow(user_token):
    """Create an article, add three comments, and retrieve them."""
    headers = {"Authorization": f"Token {user_token}"}

    # 1. Create an article
    article_payload = {
        "article": {
            "title": "Multi Comment Article",
            "description": "Testing multiple comments",
            "body": "Article body content",
        }
    }
    create_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    article_data = create_resp.json()
    slug = article_data["slug"]

    # 2. Add three comments
    comments = ["First comment", "Second comment", "Third comment"]
    for body in comments:
        comment_payload = {"comment": {"body": body}}
        requests.post(f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=headers)

    # 3. Retrieve comments
    requests.get(f"{BASE_URL}/articles/{slug}/comments")
