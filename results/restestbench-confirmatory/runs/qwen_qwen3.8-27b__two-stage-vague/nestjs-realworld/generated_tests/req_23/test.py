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
    assert resp.status_code == 201, f"Failed to register user: {resp.text}"
    data = resp.json()
    assert "user" in data
    token = data["user"]["token"]
    return token, username


def _create_article(token, title, description, body, tag_list=None):
    """Create an article and return the slug."""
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
    assert resp.status_code == 201, f"Failed to create article: {resp.text}"
    data = resp.json()
    assert "slug" in data
    return data["slug"]


def test_feed_pagination_with_limit_and_offset():
    # Register a user
    token, username = _register_user()
    headers = {"Authorization": f"Token {token}"}

    # Create 5 articles to ensure we have enough for pagination testing
    slugs = []
    for i in range(5):
        slug = _create_article(
            token,
            f"Test Article {i}",
            f"Description for article {i}",
            f"Body for article {i}",
        )
        slugs.append(slug)

    # Test 1: GET /api/articles/feed with a limit parameter returns at most the specified number of articles.
    resp = requests.get(f"{BASE_URL}/articles/feed", params={"limit": 3}, headers=headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert "articles" in data
    assert "articlesCount" in data
    assert len(data["articles"]) <= 3, f"Expected at most 3 articles, got {len(data['articles'])}"

    # Test 2: GET /api/articles/feed with an offset parameter skips the specified number of articles from the beginning of the feed.
    # First, get the full feed to know the order
    resp_full = requests.get(f"{BASE_URL}/articles/feed", headers=headers)
    assert resp_full.status_code == 200
    full_data = resp_full.json()
    full_articles = full_data["articles"]
    
    if len(full_articles) > 2:
        # Get feed with offset=2
        resp_offset = requests.get(f"{BASE_URL}/articles/feed", params={"offset": 2}, headers=headers)
        assert resp_offset.status_code == 200
        offset_data = resp_offset.json()
        offset_articles = offset_data["articles"]
        
        # The first article in the offset response should be the 3rd article in the full list
        if len(full_articles) >= 3:
            assert offset_articles[0]["slug"] == full_articles[2]["slug"], \
                f"Expected first offset article to be {full_articles[2]['slug']}, got {offset_articles[0]['slug']}"

    # Test 3: GET /api/articles/feed with both limit and offset parameters returns the correct subset of articles based on the offset and limit.
    if len(full_articles) >= 4:
        resp_both = requests.get(
            f"{BASE_URL}/articles/feed",
            params={"offset": 1, "limit": 2},
            headers=headers,
        )
        assert resp_both.status_code == 200
        both_data = resp_both.json()
        both_articles = both_data["articles"]
        
        assert len(both_articles) == 2, f"Expected 2 articles, got {len(both_articles)}"
        # The articles should be the 2nd and 3rd from the full list
        assert both_articles[0]["slug"] == full_articles[1]["slug"], \
            f"Expected first article to be {full_articles[1]['slug']}, got {both_articles[0]['slug']}"
        assert both_articles[1]["slug"] == full_articles[2]["slug"], \
            f"Expected second article to be {full_articles[2]['slug']}, got {both_articles[1]['slug']}"

    # Test 4: GET /api/articles/feed returns an articlesCount that reflects the total number of articles available in the feed, independent of the limit and offset parameters.
    resp_limit = requests.get(f"{BASE_URL}/articles/feed", params={"limit": 1}, headers=headers)
    assert resp_limit.status_code == 200
    limit_data = resp_limit.json()
    
    resp_offset = requests.get(f"{BASE_URL}/articles/feed", params={"offset": 1}, headers=headers)
    assert resp_offset.status_code == 200
    offset_data = resp_offset.json()
    
    resp_no_params = requests.get(f"{BASE_URL}/articles/feed", headers=headers)
    assert resp_no_params.status_code == 200
    no_params_data = resp_no_params.json()
    
    # articlesCount should be the same regardless of limit/offset
    assert limit_data["articlesCount"] == no_params_data["articlesCount"], \
        f"articlesCount with limit ({limit_data['articlesCount']}) should equal articlesCount without params ({no_params_data['articlesCount']})"
    assert offset_data["articlesCount"] == no_params_data["articlesCount"], \
        f"articlesCount with offset ({offset_data['articlesCount']}) should equal articlesCount without params ({no_params_data['articlesCount']})"
