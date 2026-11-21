import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def auth_token():
    # Register a new user
    register_payload = {
        "user": {
            "username": "commentuser1",
            "email": "commentuser1@test.com",
            "password": "pass123"
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code in (200, 201)
    reg_json = reg_resp.json()
    assert "user" in reg_json
    # Log in to obtain a token
    login_payload = {
        "user": {
            "email": "commentuser1@test.com",
            "password": "pass123"
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code in (200, 201)
    login_json = login_resp.json()
    assert "user" in login_json and "token" in login_json["user"]
    return login_json["user"]["token"]


def test_create_comment_flow(auth_token):
    headers = {"Authorization": f"Token {auth_token}"}

    # Create an article
    article_payload = {
        "article": {
            "title": "Comment Test Article",
            "description": "Test description",
            "body": "Test body"
        }
    }
    create_article_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=headers
    )
    assert create_article_resp.status_code in (200, 201)
    article_json = create_article_resp.json()
    # The response schema for article creation is unwrapped, containing a 'slug' field directly
    assert "slug" in article_json
    slug = article_json["slug"]

    # Post a comment on the article
    comment_payload = {
        "comment": {
            "body": "This is my test comment"
        }
    }
    post_comment_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=headers
    )
    assert post_comment_resp.status_code in (200, 201)
    comment_json = post_comment_resp.json()
    # The response contains an 'article' object with a 'comments' array
    assert "article" in comment_json
    assert "comments" in comment_json["article"]

    # Retrieve comments for the article
    get_comments_resp = requests.get(
        f"{BASE_URL}/articles/{slug}/comments", headers=headers
    )
    assert get_comments_resp.status_code == 200
    comments_json = get_comments_resp.json()
    # Ensure the response structure includes a 'comments' list
    assert "comments" in comments_json
    # No further assertions about comment contents, per the empty planned_assertions list
