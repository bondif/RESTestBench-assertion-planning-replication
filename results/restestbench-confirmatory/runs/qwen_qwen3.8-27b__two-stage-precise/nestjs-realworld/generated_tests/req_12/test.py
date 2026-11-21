import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_article_tag_filtering():
    # Create a unique user
    unique_id = str(uuid.uuid4())
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    # Register user
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}}
    )
    assert resp.status_code == 201, f"User registration failed: {resp.text}"
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create article1
    resp1 = requests.post(
        f"{BASE_URL}/articles",
        headers=headers,
        json={
            "article": {
                "title": "First Tagged Article",
                "description": "desc1",
                "body": "body1",
                "tagList": ["javascript", "testing"]
            }
        }
    )
    assert resp1.status_code == 201, f"Article1 creation failed: {resp1.text}"

    # Create article2
    resp2 = requests.post(
        f"{BASE_URL}/articles",
        headers=headers,
        json={
            "article": {
                "title": "Second Tagged Article",
                "description": "desc2",
                "body": "body2",
                "tagList": ["python", "testing"]
            }
        }
    )
    assert resp2.status_code == 201, f"Article2 creation failed: {resp2.text}"

    # Create article3
    resp3 = requests.post(
        f"{BASE_URL}/articles",
        headers=headers,
        json={
            "article": {
                "title": "No Match Article",
                "description": "desc3",
                "body": "body3",
                "tagList": ["ruby"]
            }
        }
    )
    assert resp3.status_code == 201, f"Article3 creation failed: {resp3.text}"

    # GET /api/articles?tag=javascript
    resp_js = requests.get(f"{BASE_URL}/articles", params={"tag": "javascript"})
    assert resp_js.status_code == 200, f"GET articles?tag=javascript failed: {resp_js.text}"
    data_js = resp_js.json()
    assert data_js["articlesCount"] == 1, f"Expected articlesCount 1 for tag=javascript, got {data_js['articlesCount']}"
    titles_js = [a["title"] for a in data_js["articles"]]
    assert titles_js == ["First Tagged Article"], f"Expected only 'First Tagged Article' for tag=javascript, got {titles_js}"

    # GET /api/articles?tag=testing
    resp_test = requests.get(f"{BASE_URL}/articles", params={"tag": "testing"})
    assert resp_test.status_code == 200, f"GET articles?tag=testing failed: {resp_test.text}"
    data_test = resp_test.json()
    assert data_test["articlesCount"] == 2, f"Expected articlesCount 2 for tag=testing, got {data_test['articlesCount']}"
    titles_test = [a["title"] for a in data_test["articles"]]
    assert "First Tagged Article" in titles_test, f"'First Tagged Article' not found in tag=testing results: {titles_test}"
    assert "Second Tagged Article" in titles_test, f"'Second Tagged Article' not found in tag=testing results: {titles_test}"

    # GET /api/articles?tag=nonexistent
    resp_none = requests.get(f"{BASE_URL}/articles", params={"tag": "nonexistent"})
    assert resp_none.status_code == 200, f"GET articles?tag=nonexistent failed: {resp_none.text}"
    data_none = resp_none.json()
    assert data_none["articlesCount"] == 0, f"Expected articlesCount 0 for tag=nonexistent, got {data_none['articlesCount']}"
