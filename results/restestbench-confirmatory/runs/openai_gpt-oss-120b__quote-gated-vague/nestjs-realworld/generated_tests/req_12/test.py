import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_user():
    uid = uuid.uuid4().hex[:8]
    return {
        "username": f"user_{uid}",
        "email": f"{uid}@example.com",
        "password": "Password123!",
    }


def _register_user(user):
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": user},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    return resp.json()["user"]


def _login_user(user):
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": user["email"], "password": user["password"]}},
    )
    assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
    return resp.json()["user"]["token"]


def _create_article(token, article):
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": article},
        headers=headers,
    )
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    return resp.json()["article"]


def test_filter_articles_by_tag():
    # ---------- Arrange ----------
    # 1. Register and log in a user
    user_data = _random_user()
    _register_user(user_data)
    token = _login_user(user_data)

    # 2. Create two articles: one with the target tag, one without
    target_tag = "filtertesttag"
    article_with_tag = {
        "title": "Article With Tag",
        "description": "desc",
        "body": "body",
        "tagList": [target_tag, "other"],
    }
    article_without_tag = {
        "title": "Article Without Tag",
        "description": "desc",
        "body": "body",
        "tagList": ["different"],
    }

    _create_article(token, article_with_tag)
    _create_article(token, article_without_tag)

    # ---------- Act ----------
    resp = requests.get(
        f"{BASE_URL}/articles",
        params={"tag": target_tag},
    )

    # ---------- Assert ----------
    # Basic response sanity
    assert resp.status_code == 200, f"Unexpected status code: {resp.status_code}"
    data = resp.json()
    assert "articles" in data, "Response JSON does not contain 'articles' key"

    # Verify each returned article contains the requested tag
    for article in data["articles"]:
        tag_list = article.get("tagList", [])
        assert isinstance(tag_list, list), "'tagList' should be a list"
        assert target_tag in tag_list, (
            f"Article slug '{article.get('slug')}' does not contain the requested tag "
            f"'{target_tag}' in its tagList {tag_list}"
        )
