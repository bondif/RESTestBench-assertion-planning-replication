import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_orphan_article_blocks_user_deletion():
    # Step 1: Create user1
    user_payload = {
        "user": {
            "username": "orphanauthor1",
            "email": "orphanauthor1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"Expected 201 for user creation, got {resp.status_code}: {resp.text}"
    user_data = resp.json()["user"]
    token = user_data["token"]
    assert user_data["username"] == "orphanauthor1"
    assert user_data["email"] == "orphanauthor1@test.com"

    # Step 2: User1 creates an article
    article_payload = {
        "article": {
            "title": "Orphan Article Test",
            "description": "Test description",
            "body": "Test body"
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert resp.status_code == 201, f"Expected 201 for article creation, got {resp.status_code}: {resp.text}"
    article_data = resp.json()
    assert article_data["title"] == "Orphan Article Test"

    # Step 3: GET /api/articles and verify article exists with author username 'orphanauthor1'
    resp = requests.get(f"{BASE_URL}/articles")
    assert resp.status_code == 200, f"Expected 200 for GET articles, got {resp.status_code}: {resp.text}"
    articles = resp.json()["articles"]
    found = False
    for art in articles:
        if art["title"] == "Orphan Article Test":
            assert art["author"]["username"] == "orphanauthor1"
            found = True
            break
    assert found, "Article 'Orphan Article Test' not found in global articles list"

    # Step 4: DELETE /api/users/orphanauthor1@test.com - expect 500
    # Note: The OpenAPI spec does not define a DELETE /users/{email} endpoint,
    # but the requirement explicitly states to call DELETE /api/users/orphanauthor1@test.com
    # and verify 500. We follow the requirement's path.
    resp = requests.delete(f"{BASE_URL}/users/orphanauthor1@test.com")
    assert resp.status_code == 500, f"Expected 500 for user deletion with FK constraint, got {resp.status_code}: {resp.text}"

    # Step 5: GET /api/articles again and verify article still exists
    resp = requests.get(f"{BASE_URL}/articles")
    assert resp.status_code == 200, f"Expected 200 for GET articles, got {resp.status_code}: {resp.text}"
    articles = resp.json()["articles"]
    found = False
    for art in articles:
        if art["title"] == "Orphan Article Test":
            found = True
            break
    assert found, "Article 'Orphan Article Test' should still exist after failed user deletion"
