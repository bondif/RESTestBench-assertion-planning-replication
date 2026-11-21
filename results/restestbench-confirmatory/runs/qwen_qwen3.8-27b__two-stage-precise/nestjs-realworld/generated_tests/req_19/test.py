import time
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_article_timestamp_update():
    # Create user
    user_payload = {
        "user": {
            "username": "timestampuser1",
            "email": "timestampuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"User creation failed: {resp.text}"
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create article
    article_payload = {
        "article": {
            "title": "Timestamp Test Article",
            "description": "Test description",
            "body": "Test body"
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    article_data = resp.json()
    slug = article_data["slug"]
    original_created = article_data["created"]
    original_updated = article_data["updated"]

    # Wait briefly to ensure timestamp difference
    time.sleep(1.1)

    # Update article
    update_payload = {
        "article": {
            "title": "Updated Timestamp Article"
        }
    }
    resp = requests.put(f"{BASE_URL}/articles/{slug}", json=update_payload, headers=headers)
    assert resp.status_code == 200, f"Article update failed: {resp.text}"

    # Get article
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Article retrieval failed: {resp.text}"
    updated_article = resp.json()["article"]

    # Assertions
    assert updated_article["created"] == original_created, "Created timestamp changed"
    assert updated_article["updated"] > original_updated, "Updated timestamp not newer"
