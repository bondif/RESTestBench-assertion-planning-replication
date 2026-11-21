import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"Failed to register user: {resp.text}"
    return resp.json()["user"]


def _create_article(token: str, title: str, description: str, body: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={"article": {"title": title, "description": description, "body": body}},
    )
    assert resp.status_code == 201, f"Failed to create article: {resp.text}"
    return resp.json()


def test_unauthorized_user_can_update_and_delete_any_article():
    # Generate unique identifiers
    unique = uuid.uuid4().hex[:8]
    author_username = f"author_{unique}"
    author_email = f"author_{unique}@example.com"
    author_password = "password123"

    attacker_username = f"attacker_{unique}"
    attacker_email = f"attacker_{unique}@example.com"
    attacker_password = "password123"

    # Register the author
    author = _register_user(author_username, author_email, author_password)
    author_token = author["token"]

    # Register the attacker (non-author)
    attacker = _register_user(attacker_username, attacker_email, attacker_password)
    attacker_token = attacker["token"]

    # Author creates an article
    article = _create_article(
        author_token,
        title=f"Test Article {unique}",
        description=f"Description {unique}",
        body=f"Body {unique}",
    )
    slug = article["slug"]

    # Attacker attempts to update the article
    update_resp = requests.put(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {attacker_token}"},
        json={"article": {"title": f"Updated Title {unique}", "description": f"Updated Desc {unique}", "body": f"Updated Body {unique}"}},
    )
    assert update_resp.status_code == 200, f"Expected 200 for unauthorized update, got {update_resp.status_code}: {update_resp.text}"

    # Attacker attempts to delete the article
    delete_resp = requests.delete(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {attacker_token}"},
    )
    assert delete_resp.status_code == 200, f"Expected 200 for unauthorized delete, got {delete_resp.status_code}: {delete_resp.text}"
