import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="session")
def user_token():
    """Register a new user and return the authentication token."""
    register_payload = {
        "user": {
            "username": "sluguser1",
            "email": "sluguser1@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    data = resp.json()
    # Structural precondition: response must contain the expected fields
    assert isinstance(data, dict) and "user" in data
    assert isinstance(data["user"], dict) and "token" in data["user"]
    return data["user"]["token"]


def test_create_duplicate_title_articles(user_token):
    """Create two articles with the same title and ensure they are both created."""
    headers = {"Authorization": f"Token {user_token}"}
    article_payload = {
        "article": {
            "title": "Duplicate Title Article",
            "description": "Test description",
            "body": "Test body content",
        }
    }

    # First article creation
    resp1 = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    data1 = resp1.json()
    assert isinstance(data1, dict) and "slug" in data1
    slug1 = data1["slug"]

    # Second article creation (same title)
    resp2 = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    data2 = resp2.json()
    assert isinstance(data2, dict) and "slug" in data2
    slug2 = data2["slug"]

    # The test does not assert on the relationship between slug1 and slug2,
    # as no explicit assertions are prescribed in the `planned_assertions` list.
    # The existence of both slugs confirms that the two creation operations succeeded.
