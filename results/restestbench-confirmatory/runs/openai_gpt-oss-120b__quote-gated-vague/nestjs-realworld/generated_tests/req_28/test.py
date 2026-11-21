import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> str:
    """Register a new user and return the JWT token."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, "user registration should succeed"
    data = resp.json()
    # The token is inside the wrapped user object
    return data["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str) -> str:
    """Create an article and return its slug."""
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 201, "article creation should succeed"
    data = resp.json()
    # The create endpoint returns an unwrapped article object
    return data["slug"]


def _update_article(token: str, slug: str, new_title: str) -> dict:
    """Update an article and return the parsed JSON response."""
    resp = requests.put(
        f"{BASE_URL}/articles/{slug}",
        json={"article": {"title": new_title}},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, "article update should succeed for any authenticated user"
    return resp.json()


def _delete_article(token: str, slug: str) -> None:
    """Delete an article; asserts successful deletion."""
    resp = requests.delete(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, "article deletion should succeed for any authenticated user"


def test_any_authenticated_user_can_update_and_delete_any_article():
    """
    Verify that any authenticated user can update and delete any article,
    demonstrating the lack of an authorization check (security vulnerability).
    """
    # ----- Arrange: create two distinct users -----
    user1_name = f"user1_{uuid.uuid4().hex[:8]}"
    user2_name = f"user2_{uuid.uuid4().hex[:8]}"
    password = "Password123!"

    token_user1 = _register_user(user1_name, f"{user1_name}@example.com", password)
    token_user2 = _register_user(user2_name, f"{user2_name}@example.com", password)

    # ----- Arrange: user1 creates an article -----
    original_title = "Original Title"
    slug = _create_article(
        token_user1,
        title=original_title,
        description="Test article",
        body="Content of the article",
    )

    # ----- Act: user2 attempts to update the article -----
    updated_title = "Updated Title by User2"
    update_resp = _update_article(token_user2, slug, updated_title)

    # ----- Assert: update succeeded and title changed -----
    assert "article" in update_resp, "response should contain 'article' wrapper"
    assert update_resp["article"]["title"] == updated_title, "title should be updated by any user"

    # ----- Act: user2 attempts to delete the same article -----
    _delete_article(token_user2, slug)

    # If we reach this point without assertion failures, the test confirms the vulnerability.
