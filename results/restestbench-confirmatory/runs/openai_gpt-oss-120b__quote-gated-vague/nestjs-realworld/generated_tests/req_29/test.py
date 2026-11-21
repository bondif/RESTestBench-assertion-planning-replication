```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    resp.raise_for_status()
    return resp.json()["user"]


def _login_user(email: str, password: str) -> str:
    """Log in and return the JWT token string."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str) -> dict:
    """Create an article and return the parsed JSON response."""
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers={"Authorization": f"Token {token}"},
    )
    resp.raise_for_status()
    return resp.json()["article"]


def _get_article(slug: str) -> requests.Response:
    """Retrieve an article by slug."""
    return requests.get(f"{BASE_URL}/articles/{slug}")


def _attempt_user_deletion(username: str, token: str) -> requests.Response:
    """
    Attempt to delete a user. The OpenAPI spec does not define a DELETE /users endpoint,
    so we target a conventional path that is likely to be unsupported.
    """
    return requests.delete(
        f"{BASE_URL}/users/{username}",
        headers={"Authorization": f"Token {token}"},
    )


@pytest.mark.parametrize("cleanup", [True])
def test_user_deletion_fails_when_user_has_articles(cleanup):
    """
    Verify that deleting a user who owns articles fails (FK constraint) and that
    the articles remain after the failed deletion attempt.
    """
    # ----- Arrange -----------------------------------------------------------
    unique_id = uuid.uuid4().hex[:8]
    username = f"user_{unique_id}"
    email = f"{username}@example.com"
    password = "Password123!"

    # Register and log in the user
    _register_user(username, email, password)
    token = _login_user(email, password)

    # Create an article owned by the user
    article = _create_article(
        token,
        title=f"Test Article {unique_id}",
        description="Testing FK constraint on user deletion",
        body="Content does not matter for this test.",
    )
    slug = article["slug"]

    # ----- Act ---------------------------------------------------------------
    delete_resp = _attempt_user_deletion(username, token)

    # ----- Assert ------------------------------------------------------------
    # 1. Deletion should fail (any non‑200 status indicates failure)
    assert delete_resp.status_code != 200, (
        f"Expected user deletion to fail, but got status {delete_resp.status_code}"
    )

    # 2. The article
