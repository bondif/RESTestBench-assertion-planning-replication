import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_update_article_flow():
    # Create a user
    user_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create an article
    article_payload = {
        "article": {
            "title": "Original Title",
            "description": "Original description",
            "body": "Original body"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201
    slug = resp.json()["slug"]

    # Update the article
    update_payload = {
        "article": {
            "title": "Updated Title",
            "description": "Updated description"
        }
    }
    resp = requests.put(f"{BASE_URL}/articles/{slug}", json=update_payload, headers=headers)
    assert resp.status_code == 200
    updated_article = resp.json()["article"]
    assert updated_article["title"] == "Updated Title"
    assert updated_article["description"] == "Updated description"
    assert updated_article["slug"] == slug

    # Retrieve the article by the original slug
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200
    retrieved_article = resp.json()["article"]
    assert retrieved_article["title"] == "Updated Title"
    assert retrieved_article["description"] == "Updated description"
