import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_article_deletion_removes_article_from_system():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    register_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_resp.status_code == 201, f"Registration failed: {register_resp.text}"
    user_data = register_resp.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_title = f"Test Article {unique_id}"
    article_payload = {
        "article": {
            "title": article_title,
            "description": "Test description",
            "body": "Test body",
            "tagList": ["test"]
        }
    }
    create_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.text}"
    article_data = create_resp.json()
    slug = article_data["slug"]

    # Step 3: Verify article exists before deletion
    get_before_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_before_resp.status_code == 200, f"Article should exist before deletion: {get_before_resp.text}"

    # Step 4: Delete the article
    delete_resp = requests.delete(f"{BASE_URL}/articles/{slug}", headers=auth_headers)
    assert delete_resp.status_code == 200, f"Article deletion failed: {delete_resp.text}"

    # Assertion 1: DELETE request returns 200 (already asserted above)

    # Assertion 2: GET request to deleted article returns 404 or 422
    get_after_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_after_resp.status_code in [404, 422], \
        f"Deleted article should not be accessible, got status {get_after_resp.status_code}"

    # Assertion 3: Deleted article is not present in the list of articles filtered by author
    list_resp = requests.get(f"{BASE_URL}/articles", params={"author": username})
    assert list_resp.status_code == 200, f"Failed to fetch article list: {list_resp.text}"
    articles_list = list_resp.json()["articles"]
    slugs_in_list = [a["slug"] for a in articles_list]
    assert slug not in slugs_in_list, f"Deleted article {slug} should not be in the article list"
