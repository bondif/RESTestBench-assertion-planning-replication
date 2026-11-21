```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )


def _login_user(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )


def _create_article(token: str, title: str, description: str, body: str, tag_list=None) -> requests.Response:
    payload = {"article": {"title": title, "description": description, "body": body}}
    if tag_list:
        payload["article"]["tagList"] = tag_list
    return requests.post(
        f"{BASE_URL}/articles",
        json=payload,
        headers={"Authorization": f"Token {token}"},
    )


def _delete_current_user(token: str) -> requests.Response:
    # The spec does not define a delete‑user endpoint, but many RealWorld implementations expose DELETE /user.
    return requests.delete(
        f"{BASE_URL}/user",
        headers={"Authorization": f"Token {token}"},
    )


def _get_current_user(token: str) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/user",
        headers={"Authorization": f"Token {token}"},
    )


@pytest.mark.parametrize("password", ["Password123!"])
def test_user_deletion_fails_when_user_has_articles(password):
    # ----------------------------------------------------------------------
    # Arrange – create a unique user and obtain an auth token
    # ----------------------------------------------------------------------
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"{username}@example.com"

    # Register
    reg_resp = _register_user(username, email, password)
    assert reg_resp.status_code == 201, f"Unexpected status on register: {reg_resp.text}"
    reg_json = reg_resp.json()
    assert "user" in reg_json, "Register response missing 'user' key"
    assert isinstance(reg_json["user"], dict), "'user' should be an object"
    assert reg_json["user"]["username"] == username
    assert reg_json["user"]["email"] == email
    assert "token" in reg_json["user"], "Register response missing token"

    # Login (to be sure token works)
    login_resp = _login_user(email, password)
    assert login_resp.status_code in (200, 201), f"Unexpected status on login: {login_resp.text}"
    login_json = login_resp.json()
    assert "user" in login_json and isinstance(login_json["user"], dict)
    token = login_json["user"]["token"]
    assert isinstance(token, str) and token, "Token must be a non‑empty string"

    # ----------------------------------------------------------------------
    # Act – create an article belonging to the user
    # ----------------------------------------------------------------------
    article_resp = _create_article(
        token,
        title="Test Article",
        description="Testing FK constraint on user deletion",
        body="Lorem ipsum dolor sit amet.",
        tag_list=["test",
