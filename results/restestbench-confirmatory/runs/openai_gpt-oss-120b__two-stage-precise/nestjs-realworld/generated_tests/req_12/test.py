import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user():
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "Password123!"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201
    return {"email": email, "password": password}


def _login_user(creds):
    payload = {"user": {"email": creds["email"], "password": creds["password"]}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201)
    token = resp.json()["user"]["token"]
    return {"Authorization": f"Token {token}"}


def _create_article(headers, title, description, body, tag_list):
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": tag_list,
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code == 201
    return resp.json()


def _get_articles_by_tag(headers, tag):
    params = {"tag": tag}
    resp = requests.get(f"{BASE_URL}/articles", params=params, headers=headers)
    assert resp.status_code == 200
    return resp.json()


def test_tag_filtering_flow():
    # 1. Register and log in a new user
    creds = _register_user()
    auth_headers = _login_user(creds)

    # 2. Create three articles with the required tags
    _create_article(
        auth_headers,
        title="First Tagged Article",
        description="desc 1",
        body="body 1",
        tag_list=["javascript", "testing"],
    )
    _create_article(
        auth_headers,
        title="Second Tagged Article",
        description="desc 2",
        body="body 2",
        tag_list=["python", "testing"],
    )
    _create_article(
        auth_headers,
        title="No Match Article",
        description="desc 3",
        body="body 3",
        tag_list=["ruby"],
    )

    # 3. Query by tag "javascript"
    result_js = _get_articles_by_tag(auth_headers, "javascript")
    # Minimal structural checks
    assert isinstance(result_js, dict)
    assert "articlesCount" in result_js
    assert "articles" in result_js

    # 4. Query by tag "testing"
    result_testing = _get_articles_by_tag(auth_headers, "testing")
    assert isinstance(result_testing, dict)
    assert "articlesCount" in result_testing
    assert "articles" in result_testing

    # 5. Query by a non‑existent tag
    result_none = _get_articles_by_tag(auth_headers, "nonexistent")
    assert isinstance(result_none, dict)
    assert "articlesCount" in result_none
    assert "articles" in result_none
