import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def _random_user():
    uid = uuid.uuid4().hex[:8]
    return {
        "username": f"user_{uid}",
        "email": f"{uid}@example.com",
        "password": "Password123!",
    }


def _register_user(session, user):
    resp = session.post(
        f"{BASE_URL}/users",
        json={"user": user},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    return resp.json()["user"]


def _login_user(session, user):
    resp = session.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": user["email"], "password": user["password"]}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    token = resp.json()["user"]["token"]
    session.headers.update({"Authorization": f"Token {token}"})
    return token


def _create_article(session, title, description, body):
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    resp = session.post(f"{BASE_URL}/articles", json=payload)
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    # UnwrappedArticleResponse returns fields directly, including slug
    return resp.json()["slug"]


def _add_comment(session, slug, comment_body):
    payload = {"comment": {"body": comment_body}}
    resp = session.post(f"{BASE_URL}/articles/{slug}/comments", json=payload)
    assert resp.status_code in (200, 201), f"Add comment failed: {resp.text}"
    article = resp.json()["article"]
    # The response contains the full list of comments; find the one we just added
    # by matching body text (assuming uniqueness in this test)
    matching = [c for c in article.get("comments", []) if c.get("body") == comment_body]
    assert matching, "Added comment not found in response"
    comment = matching[-1]  # take the last matching comment
    return comment["id"]


@pytest.mark.usefixtures("tmp_path")
def test_multiple_comments_receive_unique_ids():
    # Setup a fresh session and user
    session = requests.Session()
    user = _random_user()
    _register_user(session, user)
    _login_user(session, user)

    # Create an article to comment on
    slug = _create_article(
        session,
        title="Test Article",
        description="Testing multiple comments",
        body="Content of the test article.",
    )

    # Add first comment
    comment_body_1 = "First comment"
    comment_id_1 = _add_comment(session, slug, comment_body_1)

    # Add second comment
    comment_body_2 = "Second comment"
    comment_id_2 = _add_comment(session, slug, comment_body_2)

    # Assertions required by the specification
    assert isinstance(comment_id_1, int), "First comment ID should be an integer"
    assert isinstance(comment_id_2, int), "Second comment ID should be an integer"
    assert comment_id_1 != comment_id_2, "Each comment should receive a unique ID"
