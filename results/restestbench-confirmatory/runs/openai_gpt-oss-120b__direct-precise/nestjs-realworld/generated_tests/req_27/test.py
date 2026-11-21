```python
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> str:
    """Register a user and return its JWT token."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"Registration failed ({resp.status_code}): {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Response is not a JSON object"
    assert "user" in data, "Missing 'user' key in registration response"
    user = data["user"]
    for field in ("email", "username", "token"):
        assert field in user, f"Missing '{field}' in user object"
        assert isinstance(user[field], str), f"'{field}' should be a string"
    return user["token"]


def _create_article(token: str, title: str, description: str = "desc", body: str = "body") -> str:
    """Create an article and return its slug."""
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed ({resp.status_code}): {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Response is not a JSON object"
    assert "article" in data, "Missing 'article' key in article creation response"
    article = data["article"]
    assert "slug" in article, "Missing 'slug' in article object"
    assert isinstance(article["slug"], str), "'slug' should be a string"
    return article["slug"]


def _delete_article(token: str, slug: str) -> None:
    """Delete an article; used for cleanup."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert resp.status_code == 200, f"Article deletion failed ({resp.status_code}): {resp.text}"


def test_empty_feed_when_user_follows_no_one():
    """
    Scenario:
    1. Register user1 (emptyfeeduser1) and user2 (emptyfeedauthor1).
    2. User2 creates an article titled 'Article by User2'.
    3. User1 (who follows nobody) requests the feed endpoint.
    4. Verify that the feed is empty (articlesCount == 0 and articles == []).
    """
    # 1. Register both users
    token_user1 = _register_user(
        username="emptyfeeduser1",
        email="emptyfeeduser1@test.com",
        password="pass123",
    )
    token_user2 = _register_user(
        username="emptyfeedauthor1",
        email="emptyfeedauthor1@test.com",
        password="pass123",
    )

    # 2. User2 creates an article
    slug = _create_article(token_user2, title="Article by User2
