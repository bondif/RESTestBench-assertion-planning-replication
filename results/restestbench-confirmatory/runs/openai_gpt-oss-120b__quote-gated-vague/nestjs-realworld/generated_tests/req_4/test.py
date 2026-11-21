import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_user():
    uid = uuid.uuid4().hex[:8]
    return {
        "username": f"user_{uid}",
        "email": f"user_{uid}@example.com",
        "password": "Password123!",
    }


def _random_article():
    uid = uuid.uuid4().hex[:8]
    return {
        "title": f"Original Title {uid}",
        "description": f"Original description {uid}",
        "body": f"Original body content {uid}",
        "tagList": ["test"],
    }


def _updated_article():
    uid = uuid.uuid4().hex[:8]
    return {
        "title": f"Updated Title {uid}",
        "description": f"Updated description {uid}",
        "body": f"Updated body content {uid}",
    }


@pytest.mark.parametrize("user_data, article_data, update_data", [
    (_random_user(), _random_article(), _updated_article())
])
def test_article_update_changes_fields_and_preserves_slug(user_data, article_data, update_data):
    # ---- Register user ----------------------------------------------------
    reg_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": user_data},
    )
    assert reg_resp.status_code == 201, f"User registration failed: {reg_resp.text}"
    token = reg_resp.json()["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # ---- Create article ----------------------------------------------------
    create_resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": article_data},
        headers=auth_headers,
    )
    assert create_resp.status_code in (200, 201), f"Article creation failed: {create_resp.text}"
    created = create_resp.json()
    # UnwrappedArticleResponse returns fields at top level
    slug = created["slug"]
    original_title = created["title"]
    original_description = created["description"]
    original_body = created["body"]

    # ---- Update article ----------------------------------------------------
    update_resp = requests.put(
        f"{BASE_URL}/articles/{slug}",
        json={"article": update_data},
        headers=auth_headers,
    )
    assert update_resp.status_code == 200, f"Article update failed: {update_resp.text}"
    updated_article = update_resp.json()["article"]

    # ---- Retrieve article -------------------------------------------------
    get_resp = requests.get(
        f"{BASE_URL}/articles/{slug}",
        headers=auth_headers,
    )
    assert get_resp.status_code == 200, f"Fetching updated article failed: {get_resp.text}"
    fetched_article = get_resp.json()["article"]

    # ---- Assertions from planned_assertions -------------------------------
    # 1. Article update preserves slug
    assert fetched_article["slug"] == slug, "Slug changed after update"

    # 2. Article update changes article fields (title, description, body)
    assert fetched_article["title"] == update_data["title"], "Title was not updated"
    assert fetched_article["description"] == update_data["description"], "Description was not updated"
    assert fetched_article["body"] == update_data["body"], "Body was not updated"

    # Optional sanity: ensure they differ from original values
    assert original_title != update_data["title"]
    assert original_description != update_data["description"]
    assert original_body != update_data["body"]
