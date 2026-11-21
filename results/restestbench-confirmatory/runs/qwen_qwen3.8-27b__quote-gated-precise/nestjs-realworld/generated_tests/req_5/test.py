import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_delete_article_flow():
    # Create a user
    user_payload = {
        "user": {
            "username": "deleteuser1",
            "email": "deleteuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code in (200, 201), f"User creation failed: {resp.text}"
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create an article
    article_payload = {
        "article": {
            "title": "Article To Delete",
            "description": "A test article",
            "body": "This is a test article body."
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.text}"
    slug = resp.json()["slug"]

    # Verify the article can be retrieved via GET /api/articles/{slug}
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Failed to retrieve article before deletion: {resp.text}"

    # Delete the article via DELETE /api/articles/{slug}
    resp = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert resp.status_code == 200, f"Article deletion failed: {resp.text}"

    # Attempt to GET the article by slug again
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert resp.status_code == 200, f"Expected 200 after deletion, got {resp.status_code}: {resp.text}"
    assert resp.json() == {}, f"Expected empty object after deletion, got: {resp.json()}"
