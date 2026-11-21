```python
import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_token():
    """Register (if needed) and log in a user, returning the auth token."""
    username = "delcommentuser1"
    email = "delcommentuser1@test.com"
    password = "pass123"

    # Register user (ignore any error if the user already exists)
    requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )

    # Log in to obtain token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    login_json = login_resp.json()
    # structural precondition: token must be present
    assert "user" in login_json and "token" in login_json["user"]
    return login_json["user"]["token"]


def test_delete_comment_flow(user_token):
    headers = {"Authorization": f"Token {user_token}"}

    # 1. Create an article
    article_payload = {
        "article": {
            "title": "Delete Comment Test",
            "description": "Test article for comment deletion",
            "body": "Article body",
            "tagList": [],
        }
    }
    create_article_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=headers
    )
    article_json = create_article_resp.json()
    # structural precondition: slug must be present in the response
    assert "slug" in article_json
    slug = article_json["slug"]

    # 2. Create a comment on the article
    comment_payload = {"comment": {"body": "Comment to delete"}}
    create_comment_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        json=comment_payload,
        headers=headers,
    )
    comment_json = create_comment_resp.json()
    # structural preconditions: article and comments array must exist
    assert "article" in comment_json
    assert "comments" in comment_json["article"]
    assert isinstance(comment_json["article"]["comments"], list)
    assert len(comment_json["article"]["comments"]) > 0
    comment = comment_json["article"]["comments"][0]
    # structural precondition: comment id must be present
    assert "id" in comment
    comment_id = comment["id"]

    # 3. Delete the comment
    delete_comment_resp = requests.delete(
