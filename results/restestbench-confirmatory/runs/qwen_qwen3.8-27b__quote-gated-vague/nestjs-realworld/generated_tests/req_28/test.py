import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the token."""
    unique = uuid.uuid4().hex[:8]
    username = f"testuser_{unique}"
    email = f"{username}@example.com"
    password = "password123"

    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}}
    )
    assert resp.status_code == 201, f"Failed to register user: {resp.text}"
    data = resp.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"], username


def _create_article(token, title, description, body):
    """Create an article and return the slug."""
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={"article": {"title": title, "description": description, "body": body}}
    )
    assert resp.status_code == 201, f"Failed to create article: {resp.text}"
    data = resp.json()
    assert "slug" in data
    return data["slug"]


def test_any_authenticated_user_can_update_and_delete_any_article():
    """
    Verify that any authenticated user can update and delete any article,
    demonstrating the lack of authorization checks (security vulnerability).
    """
    # Register two distinct users
    token1, username1 = _register_user()
    token2, username2 = _register_user()

    # User 1 creates an article
    unique = uuid.uuid4().hex[:8]
    title = f"Article by user1_{unique}"
    description = f"Description for article_{unique}"
    body = f"Body content for article_{unique}"
    slug = _create_article(token1, title, description, body)

    # User 2 attempts to update User 1's article
    new_title = f"Updated title by user2_{unique}"
    new_description = f"Updated description by user2_{unique}"
    new_body = f"Updated body by user2_{unique}"

    update_resp = requests.put(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token2}"},
        json={"article": {"title": new_title, "description": new_description, "body": new_body}}
    )

    # Assert that the update was successful (no authorization check)
    assert update_resp.status_code == 200, (
        f"Expected user2 to successfully update user1's article (no auth check), "
        f"but got status {update_resp.status_code}: {update_resp.text}"
    )

    # Verify the article was actually updated
    update_data = update_resp.json()
    assert "article" in update_data
    assert update_data["article"]["title"] == new_title
    assert update_data["article"]["description"] == new_description
    assert update_data["article"]["body"] == new_body

    # User 2 attempts to delete User 1's article
    delete_resp = requests.delete(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token2}"}
    )

    # Assert that the deletion was successful (no authorization check)
    assert delete_resp.status_code == 200, (
        f"Expected user2 to successfully delete user1's article (no auth check), "
        f"but got status {delete_resp.status_code}: {delete_resp.text}"
    )

    # Verify the article is no longer accessible
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_resp.status_code == 404, (
        f"Expected article to be deleted (404), but got status {get_resp.status_code}"
    )
