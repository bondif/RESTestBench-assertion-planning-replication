import time
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_article_timestamps_updated_on_update():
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
    article = resp.json()
    slug = article["slug"]
    original_created = article["created"]
    original_updated = article["updated"]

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
    assert resp.status_code == 200, f"Article get failed: {resp.text}"
    updated_article = resp.json()["article"]

    # Assertions based on planned_assertions
    # 1. The 'created' timestamp of the article remains unchanged after an update operation.
    assert updated_article["created"] == original_created, (
        f"Created timestamp changed: original={original_created}, updated={updated_article['created']}"
    )

    # 2. The 'updated' timestamp of the article is newer than the original after an update operation.
    assert updated_article["updated"] != original_updated, (
        f"Updated timestamp did not change: original={original_updated}, updated={updated_article['updated']}"
    )
    # Ensure it's newer (string comparison works for ISO 8601 timestamps)
    assert updated_article["updated"] > original_updated, (
        f"Updated timestamp is not newer: original={original_updated}, updated={updated_article['updated']}"
    )
