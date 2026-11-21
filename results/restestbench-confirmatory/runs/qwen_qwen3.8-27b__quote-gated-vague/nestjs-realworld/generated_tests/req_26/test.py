import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_multiple_comments_unique_ids():
    # Register a new user
    unique = uuid.uuid4().hex[:8]
    username = f"testuser_{unique}"
    email = f"test_{unique}@example.com"
    password = "password123"

    reg_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}}
    )
    assert reg_resp.status_code == 201, f"Registration failed: {reg_resp.text}"
    token = reg_resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create an article
    article_title = f"Test Article {unique}"
    article_resp = requests.post(
        f"{BASE_URL}/articles",
        headers=headers,
        json={"article": {"title": article_title, "description": "desc", "body": "body"}}
    )
    assert article_resp.status_code == 201, f"Article creation failed: {article_resp.text}"
    slug = article_resp.json()["slug"]

    # Add multiple comments
    comment_bodies = [f"Comment 1 {unique}", f"Comment 2 {unique}", f"Comment 3 {unique}"]
    comment_ids = []

    for body in comment_bodies:
        comment_resp = requests.post(
            f"{BASE_URL}/articles/{slug}/comments",
            headers=headers,
            json={"comment": {"body": body}}
        )
        assert comment_resp.status_code in [200, 201], f"Comment creation failed: {comment_resp.text}"
        comment_data = comment_resp.json()["article"]["comments"]
        # Find the comment we just added (last one)
        last_comment = comment_data[-1]
        assert last_comment["body"] == body
        comment_ids.append(last_comment["id"])

    # Assert multiple comments can be added
    assert len(comment_ids) == 3

    # Assert each added comment has a unique ID
    assert len(set(comment_ids)) == len(comment_ids)
