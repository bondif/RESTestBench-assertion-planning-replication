import uuid
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]


def _login_user(email: str, password: str) -> str:
    """Log in and return the JWT token."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str) -> str:
    """Create an article and return its slug."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    # POST /articles returns an unwrapped article object
    return resp.json()["slug"]


def _update_article(token: str, slug: str, new_title: str) -> requests.Response:
    """Attempt to update an article's title."""
    headers = {"Authorization": f"Token {token}"}
    payload = {"article": {"title": new_title}}
    return requests.put(f"{BASE_URL}/articles/{slug}", json=payload, headers=headers)


def _delete_article(token: str, slug: str) -> requests.Response:
    """Attempt to delete an article."""
    headers = {"Authorization": f"Token {token}"}
    return requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)


def test_authenticated_user_can_update_and_delete_any_article():
    """
    Verify that an authenticated user can update and delete any article,
    regardless of ownership, receiving a 200 response for both operations.
    """
    # Unique user data
    uid_a = uuid.uuid4().hex[:8]
    uid_b = uuid.uuid4().hex[:8]

    user_a = {
        "username": f"userA_{uid_a}",
        "email": f"userA_{uid_a}@example.com",
        "password": "Password123!",
    }
    user_b = {
        "username": f"userB_{uid_b}",
        "email": f"userB_{uid_b}@example.com",
        "password": "Password123!",
    }

    # Register both users
    _register_user(**user_a)
    _register_user(**user_b)

    # Obtain auth tokens
    token_a = _login_user(user_a["email"], user_a["password"])
    token_b = _login_user(user_b["email"], user_b["password"])

    # User A creates an article
    slug = _create_article(
        token=token_a,
        title="Original Title",
        description="Original description",
        body="Original body content",
    )

    # User B attempts to update the article
    update_resp = _update_article(token=token_b, slug=slug, new_title="Hacked Title")
    assert update_resp.status_code == 200, "Update should succeed with 200"

    # User B attempts to delete the article
    delete_resp = _delete_article(token=token_b, slug=slug)
    assert delete_resp.status_code == 200, "Delete should succeed with 200"
