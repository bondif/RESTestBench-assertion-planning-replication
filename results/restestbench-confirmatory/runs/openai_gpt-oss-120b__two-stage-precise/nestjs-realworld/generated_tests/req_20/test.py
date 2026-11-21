import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_duplicate_article_slugs():
    # 1. Register a new user (sluguser1)
    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "sluguser1",
                "email": "sluguser1@test.com",
                "password": "pass123",
            }
        },
    )
    # Structural precondition: response contains a user object with a token
    register_json = register_resp.json()
    assert "user" in register_json
    assert "token" in register_json["user"]
    token = register_json["user"]["token"]

    auth_headers = {"Authorization": f"Token {token}"}

    # 2. Create the first article with the duplicate title
    article_payload = {
        "article": {
            "title": "Duplicate Title Article",
            "description": "First article description",
            "body": "First article body",
        }
    }
    first_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=auth_headers
    )
    first_json = first_resp.json()
    # Structural precondition: response contains a slug field
    assert "slug" in first_json
    first_slug = first_json["slug"]

    # 3. Create the second article with the same title
    second_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=auth_headers
    )
    second_json = second_resp.json()
    # Structural precondition: response contains a slug field
    assert "slug" in second_json
    second_slug = second_json["slug"]

    # The test exercises the duplicate‑title slug generation.
    # No further assertions are made because the planned_assertions list is empty.
