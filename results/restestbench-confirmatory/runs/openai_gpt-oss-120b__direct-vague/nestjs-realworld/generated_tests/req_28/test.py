```python
import uuid
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Response missing 'user' key"
    return data["user"]


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Login response malformed"
    return data["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str, tag_list=None) -> dict:
    if tag_list is None:
        tag_list = []
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body, "tagList": tag_list}},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    data = resp.json()
    # Unwrapped response (no 'article' wrapper)
    for field in ("slug", "title", "description", "body", "tagList", "created", "updated", "favoriteCount"):
        assert field in data, f"Created article missing field '{field}'"
    return data


def _update_article(token: str, slug: str, update_fields: dict) -> dict:
    resp = requests.put(
        f"{BASE_URL}/articles/{slug}",
        json={"article": update_fields},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, f"Article update failed: {resp.text}"
    data = resp.json()
    assert "article" in data, "Update response missing 'article' wrapper"
    return data["article"]


def _delete_article(token: str, slug: str) -> None:
    resp = requests.delete(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, f"Article deletion failed: {resp.text}"
    # EmptyOkResponse has no content; ensure body is empty
    assert resp.text == "" or resp.text is None, "Delete response should be empty"


def test_any_user_can_update_and_delete_any_article():
    # ----- Arrange: create two distinct users -----
    uid1 = uuid.uuid4().hex[:8]
    uid2 = uuid.uuid4().hex[:8]

    user1 = {
        "username": f"user1_{uid1}",
        "email": f"user1_{uid1}@example.com",
        "password": "Password123!",
    }
    user2 = {
        "username": f"user2_{uid2}",
        "email": f"user2_{uid2}@example.com",
        "password": "Password123!",
    }

    _register_user(**user1)
    _register_user(**user2)

    token1 = _login_user(user1["email"], user1["password"])
    token2 = _login_user(user2["email"], user2["password"])

    # ----- Act: user1 creates an article -----
    article = _create_article(
        token=token1,
        title="Original Title",
        description="Original description",
        body="Original body content",
    )
    slug = article["slug"]
    original_title = article["title"]

    # ----- Assert: user2 can update the article created by user1 -----
    new_title = "Hijacked Title"
    updated_article = _update_article(
        token=token2,
        slug=slug,
        update_fields={"title": new_title},
    )
    assert updated_article["slug"] == slug, "Slug should remain unchanged after update"
    assert updated_article["title"] == new_title, "Title was not updated correctly"
    # other fields should still be present
    for field in ("description", "body", "tagList", "created", "updated", "author"):
        assert field in updated_article, f"Updated article missing field '{field
