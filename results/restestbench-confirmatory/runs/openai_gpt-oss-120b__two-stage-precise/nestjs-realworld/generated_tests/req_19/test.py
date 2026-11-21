import time

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="module")
def user_token():
    """Register a new user and return the authentication token."""
    payload = {
        "user": {
            "username": "timestampuser1",
            "email": "timestampuser1@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # Structural precondition: registration succeeded and token is present
    assert resp.status_code in (200, 201)
    data = resp.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"]


def test_article_timestamp_update(user_token):
    """Create an article, update its title, and retrieve it."""
    headers = {"Authorization": f"Token {user_token}"}

    # 1. Create an article
    create_payload = {
        "article": {
            "title": "Timestamp Test Article",
            "description": "Test description",
            "body": "Test body",
        }
    }
    create_resp = requests.post(f"{BASE_URL}/articles", json=create_payload, headers=headers)
    assert create_resp.status_code in (200, 201)
    create_data = create_resp.json()

    # Structural checks for needed fields
    for field in ("slug", "created", "updated"):
        assert field in create_data

    slug = create_data["slug"]
    original_created = create_data["created"]
    original_updated = create_data["updated"]

    # 2. Wait briefly to ensure a measurable time difference
    time.sleep(1)

    # 3. Update the article's title
    update_payload = {"article": {"title": "Updated Timestamp Article"}}
    update_resp = requests.put(f"{BASE_URL}/articles/{slug}", json=update_payload, headers=headers)
    assert update_resp.status_code == 200
    update_data = update_resp.json()
    assert "article" in update_data
    assert update_data["article"]["slug"] == slug

    # 4. Retrieve the article
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert get_resp.status_code == 200
    get_data = get_resp.json()
    assert "article" in get_data
    article = get_data["article"]

    # Structural checks on the retrieved article
    assert article["slug"] == slug
    assert "created" in article
    assert "updated" in article

    # Note: No assertions about timestamp values are made because the
    # `planned_assertions` list is empty. The test merely exercises the
    # relevant API operations.
