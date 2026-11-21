import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    data = resp.json()
    assert "user" in data and "token" in data["user"], "Token missing in login response"
    return data["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str, tags) -> dict:
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": {
                "title": title,
                "description": description,
                "body": body,
                "tagList": tags,
            }
        },
    )
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly
    for field in ("slug", "title", "description", "body", "tagList", "created", "updated"):
        assert field in data, f"Missing field '{field}' in create response"
    assert isinstance(data["slug"], str)
    assert isinstance(data["tagList"], list)
    return data


def _delete_article(token: str, slug: str) -> requests.Response:
    return requests.delete(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token}"},
    )


def _get_article(slug: str) -> requests.Response:
    return requests.get(f"{BASE_URL}/articles/{slug}")


def test_article_deletion_removes_article():
    # ----- Arrange: create a unique user -----
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"{username}@example.com"
    password = "Password123!"

    reg_resp = _register_user(username, email, password)
    assert reg_resp.status_code in (200, 201), f"User registration failed: {reg_resp.text}"
    reg_data = reg_resp.json()
    assert "user" in reg_data and "token" in reg_data["user"], "Registration response malformed"

    token = _login_user(email, password)

    # ----- Act: create an article -----
    article_data = _create_article(
        token,
        title="Deletion Test Article",
        description="Testing deletion",
        body="Content of the article",
        tags=["test", "deletion"],
    )
    slug = article_data["slug"]
    assert slug, "Slug should not be empty"

    # ----- Act: delete the article -----
    del_resp = _delete_article(token, slug)
    assert del_resp.status_code == 200, f"Delete failed: {del_resp.text}"
    # EmptyOkResponse has no body; ensure it's empty or JSON parsing fails gracefully
    try:
        assert not del_resp.content, "Delete response should have no content"
    except AssertionError:
        # Some implementations may return an empty JSON object
        assert del_resp.json() == {}, "Delete response should be empty JSON"

    # ----- Assert: article is no longer retrievable -----
    get_resp = _get_article(slug)
    # According to the spec, a non‑existent article yields a 422 error
    assert get_resp.status_code == 422, f"Expected 422 after deletion, got {get_resp.status_code}"
