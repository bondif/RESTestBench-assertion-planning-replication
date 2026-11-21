```python
import string
import random
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def _random_str(length=8):
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def test_multiple_comments_unique_ids():
    # ---------- 1. Register a new user ----------
    username = f"user_{_random_str()}"
    email = f"{username}@example.com"
    password = "Password123!"

    reg_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert reg_resp.status_code == 201, f"User registration failed: {reg_resp.text}"
    reg_json = reg_resp.json()
    assert "user" in reg_json and "token" in reg_json["user"]
    token = reg_json["user"]["token"]

    # ---------- 2. Create an article ----------
    headers = {"Authorization": f"Token {token}"}
    article_data = {
        "article": {
            "title": f"Test Article {_random_str()}",
            "description": "Test description",
            "body": "Test body content",
            "tagList": [],
        }
    }
    art_resp = requests.post(f"{BASE_URL}/articles", json=article_data, headers=headers)
    assert art_resp.status_code == 201, f"Article creation failed: {art_resp.text}"
    art_json = art_resp.json()
    # UnwrappedArticleResponse returns fields directly, not under "article"
    for field in ("slug", "title", "description", "body"):
        assert field in art_json, f"Missing field '{field}' in article response"
    slug = art_json["slug"]

    # ---------- 3. Add first comment ----------
    comment1_body = "First comment"
    comment1_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        json={"comment": {"body": comment1_body}},
        headers=headers,
    )
    assert comment1_resp.status_code in (200, 201), f"First comment failed: {comment1_resp.text}"
    comment1_json = comment1_resp.json()
    assert "article" in comment1_json and "comments" in comment1_json["article"]
    comments_list = comment1_json["article"]["comments"]
    assert any(c["body"] == comment1_body for c in comments_list), "First comment not found in response"
    comment1_id = next(c["id"] for c in comments_list if c["body"] == comment1_body)
    assert isinstance(comment1_id, int), "Comment ID should be integer"

    # ---------- 4. Add second comment ----------
    comment2_body = "Second comment"
    comment2_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        json={"comment": {"body": comment2_body}},
        headers=headers,
    )
    assert comment2_resp.status_code in (200, 201), f"Second comment failed: {comment2_resp.text}"
    comment2_json = comment2_resp.json()
    assert "article" in comment2_json and "comments" in comment2_json["article"]
    comments_list = comment2_json["article"]["comments"]
    assert any(c["body"] == comment2_body for c in comments_list), "Second comment not found in response"
    comment2_id = next(c["id"] for c in comments_list if c["body"] == comment2_body)
    assert isinstance(comment2_id, int), "Comment ID should be integer"

    # ---------- 5. Verify both comments exist with unique IDs ----------
    get_comments_resp = requests.get(
        f"{BASE_URL}/articles/{slug}/comments", headers=headers
    )
    assert get_comments_resp.status_code == 200, f"Fetching comments failed: {get_comments_resp.text}"
    get_comments_json = get_comments_resp.json()
    assert "comments" in get_comments_json, "Missing 'comments' key in response"
    comments = get_comments_json["comments"]
    # Ensure at least the two we added are present
