```python
import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the token."""
    unique = uuid.uuid4().hex[:8]
    username = f"testuser_{unique}"
    email = f"{username}@example.com"
    password = "password123"

    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"Registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data
    return data["user"]["token"], username


def _create_article(token, title, description, body, tag_list=None):
    """Create an article and return the article object."""
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    if tag_list:
        payload["article"]["tagList"] = tag_list

    resp = requests.post(
        f"{BASE_URL}/articles",
        json=payload,
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    return resp.json()


def test_article_pagination_with_limit_and_offset():
    # Register a user
    token, username = _register_user()
    auth_headers = {"Authorization": f"Token {token}"}

    # Create 5 articles to ensure we have enough for pagination testing
    slugs = []
    for i in range(5):
        article = _create_article(
            token,
            title=f"Test Article {i}",
            description=f"Description for article {i}",
            body=f"Body for article {i}",
            tag_list=["test"],
        )
        slugs.append(article["slug"])

    # Test 1: GET /api/articles with limit=2 returns exactly 2 articles
    resp = requests.get(f"{BASE_URL}/articles", params={"limit": 2})
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert "articles" in data
    assert "articlesCount" in data
    assert len(data["articles"]) == 2, f"Expected 2 articles, got {len(data['articles'])}"

    # Test 2: GET /api/articles with limit=2 and offset=0 returns the first 2 articles
    resp_page1 = requests.get(f"{BASE_URL}/articles", params={"limit": 2, "offset": 0})
    assert resp_page1.status_code == 200
    page1_data = resp_page1.json()
    assert len(page1_data["articles"]) == 2
    page1_slugs = [a["slug"] for a in page1_data["articles"]]

    # Test 3: GET /api/articles with limit=2 and offset=2 returns the next 2 articles, distinct from the first page
    resp_page2 = requests.get(f"{BASE_URL}/articles", params={"limit": 2, "offset": 2})
    assert resp_page2.status_code == 200
    page2_data = resp_page2.json()
    assert len(page2_data["articles"]) == 2
    page2_slugs = [a["slug"] for a in page2_data["articles"]]

    # The two pages should be distinct (no overlap)
    assert set(page1_slugs).isdisjoint(set(page2_slugs)), "Pages should not overlap"

    # Test 4: articlesCount remains consistent regardless of limit and offset
    resp_no_params = requests.get(f"{BASE_URL}/articles")
    assert resp_no_params.status_code == 200
    no_params_count = resp_no_params.json()["articlesCount"]

    resp_limit2 = requests.get(f"{BASE_URL}/articles", params={"limit": 2})
    limit2_count = resp_limit2.json()["articlesCount"]

    resp_limit2_offset2 = requests.get(f"{BASE_URL}/articles", params={"limit": 2, "offset": 2})
    limit2_offset2_count = resp_limit2_offset2.json()["articlesCount"]

    assert no_params_count == limit2_count == limit2_offset2_count, (
        f"articlesCount should be consistent: {no_params_count}, {limit2_count}, {limit2_offset2_count}"
    )

    # Test 5: Each article in the paginated response contains all required fields
    required_fields = ["slug", "title", "description", "tagList", "created", "updated", "favoriteCount", "author"]
    for page_data in [page1_data, page2_data]:
        for article in page_data["articles"]:
            for field in required_fields:
                assert field in article, f"Missing required field '{field}' in article: {article}"

    # Test 6: GET /api/articles/feed with limit=1 returns exactly 1 article for an authenticated user who follows at least one author
    # First, we need to follow another user. Let's register a second user and have the first user follow them.
    token2, username2 = _register_user()
    
    # User 1 follows User 2
    resp_follow = requests.post(
        f"{BASE_URL}/profiles/{username2}/follow",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp_follow.status_code in [200, 201], f"Follow failed: {resp_follow.text}"

    # User 2 creates an article
    _create_article(
        token2,
        title="Feed Article",
        description="Feed description",
        body="Feed body",
        tag_list=["feed"],
    )

    # Now User 1 should see User 2's article in their feed
    resp_feed = requests.get(
        f"{BASE_URL}/articles/feed",
        params={"limit": 1},
        headers={"Authorization": f"Token {token}"},
    )
    assert resp_feed.status_code == 200, f"Feed request failed: {resp_feed.text}"
    feed_data = resp_feed.json()
    assert "articles" in feed_data
    assert "articlesCount" in feed_data
    assert len(feed_data["articles"]) == 1, f"Expected 1 article in feed, got {len(feed_data['articles'])}"

    # Test 7: GET /api/articles/feed with offset greater than the total number of feed articles
