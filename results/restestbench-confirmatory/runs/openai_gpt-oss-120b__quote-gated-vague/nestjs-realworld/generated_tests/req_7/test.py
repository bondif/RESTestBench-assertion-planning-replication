import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(email: str, password: str, username: str) -> dict:
    payload = {
        "user": {
            "email": email,
            "password": password,
            "username": username,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]


def login_user(email: str, password: str) -> str:
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> str:
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    # The response schema for creation is UnwrappedArticleResponse which contains "slug"
    return resp.json()["slug"]


def create_comment(token: str, slug: str, comment_body: str) -> dict:
    payload = {"comment": {"body": comment_body}}
    headers = {"Authorization": f"Token {token}"}
    url = f"{BASE_URL}/articles/{slug}/comments"
    resp = requests.post(url, json=payload, headers=headers)
    # According to the spec, 201 or 200 are possible success codes
    assert resp.status_code in (200, 201)
    return resp.json()


def get_comments(token: str, slug: str) -> list:
    headers = {"Authorization": f"Token {token}"}
    url = f"{BASE_URL}/articles/{slug}/comments"
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()["comments"]


def comment_body_in_response(comments: list, body: str) -> bool:
    return any(comment.get("body") == body for comment in comments)


def test_comment_creation_and_retrieval():
    # ----- Arrange ---------------------------------------------------------
    unique_id = uuid.uuid4().hex[:8]
    email = f"user_{unique_id}@example.com"
    password = "Password123!"
    username = f"user_{unique_id}"

    # Register and log in
    register_user(email, password, username)
    token = login_user(email, password)

    # Create an article to comment on
    title = f"Test Article {unique_id}"
    description = "Test description"
    body = "Test body content"
    slug = create_article(token, title, description, body)

    comment_body = f"Test comment {unique_id}"

    # ----- Act -------------------------------------------------------------
    # Create a comment
    create_resp = create_comment(token, slug, comment_body)

    # ----- Assert ----------------------------------------------------------
    # Assertion 1: comment creation adds comment to article (evidence from response)
    assert "article" in create_resp, "Response should contain 'article' key"
    article_comments = create_resp["article"].get("comments", [])
    assert comment_body_in_response(
        article_comments, comment_body
    ), "Created comment should appear in the article's comments in the creation response"

    # Assertion 2: comment can be retrieved via GET comments endpoint
    retrieved_comments = get_comments(token, slug)
    assert comment_body_in_response(
        retrieved_comments, comment_body
    ), "Created comment should be retrievable via the comments endpoint"
