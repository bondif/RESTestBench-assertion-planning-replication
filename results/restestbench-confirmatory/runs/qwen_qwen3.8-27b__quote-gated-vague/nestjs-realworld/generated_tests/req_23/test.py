import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_feed_pagination_limit_and_offset():
    # Create a unique user to ensure isolation
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "password123"

    # Register a new user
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
    headers = {"Authorization": f"Token {token}"}

    # Create multiple articles to have content in the feed
    # Note: The feed shows articles from users you follow.
    # To make the feed non-empty, we need to follow a user who has articles.
    # However, creating articles for the current user won't show up in their own feed unless they follow themselves (which is usually not allowed or not standard).
    # Let's create a second user, have them create articles, and have the first user follow the second user.
    
    username2 = f"testuser2_{uuid.uuid4().hex[:8]}"
    email2 = f"{username2}@example.com"
    password2 = "password123"

    register_payload2 = {
        "user": {
            "username": username2,
            "email": email2,
            "password": password2
        }
    }
    register_resp2 = requests.post(f"{BASE_URL}/users", json=register_payload2)
    assert register_resp2.status_code == 201, f"Registration of second user failed: {register_resp2.text}"
    user_data2 = register_resp2.json()["user"]
    token2 = user_data2["token"]
    headers2 = {"Authorization": f"Token {token2}"}

    # Create 3 articles for the second user
    slugs = []
    for i in range(3):
        article_payload = {
            "article": {
                "title": f"Article {i} by {username2}",
                "description": f"Description {i}",
                "body": f"Body {i}",
                "tagList": ["test"]
            }
        }
        article_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers2)
        assert article_resp.status_code == 201, f"Article creation failed: {article_resp.text}"
        slugs.append(article_resp.json()["slug"])

    # First user follows the second user
    follow_resp = requests.post(f"{BASE_URL}/profiles/{username2}/follow", headers=headers)
    assert follow_resp.status_code in [200, 201], f"Follow failed: {follow_resp.text}"

    # Now test pagination on the feed
    # Test limit
    limit = 2
    offset = 0
    feed_resp = requests.get(
        f"{BASE_URL}/articles/feed",
        params={"limit": limit, "offset": offset},
        headers=headers
    )
    assert feed_resp.status_code == 200, f"Feed request failed: {feed_resp.text}"
    feed_data = feed_resp.json()
    
    # Assertion 1: The feed endpoint supports a limit parameter to restrict the number of returned items.
    assert "articles" in feed_data
    assert len(feed_data["articles"]) <= limit, f"Expected at most {limit} articles, got {len(feed_data['articles'])}"
    
    # Since we created 3 articles and followed the author, we should have 3 articles in the feed.
    # With limit=2, we should get exactly 2.
    assert len(feed_data["articles"]) == 2, f"Expected exactly 2 articles with limit=2, got {len(feed_data['articles'])}"

    # Test offset
    limit2 = 2
    offset2 = 1
    feed_resp2 = requests.get(
        f"{BASE_URL}/articles/feed",
        params={"limit": limit2, "offset": offset2},
        headers=headers
    )
    assert feed_resp2.status_code == 200, f"Feed request with offset failed: {feed_resp2.text}"
    feed_data2 = feed_resp2.json()
    
    # Assertion 2: The feed endpoint supports an offset parameter to skip items before returning results.
    assert "articles" in feed_data2
    # With 3 total articles, offset=1, limit=2, we should get 2 articles (the 2nd and 3rd).
    assert len(feed_data2["articles"]) == 2, f"Expected exactly 2 articles with offset=1 and limit=2, got {len(feed_data2['articles'])}"
    
    # Verify that the articles returned with offset are different from the first page
    first_page_slugs = [a["slug"] for a in feed_data["articles"]]
    second_page_slugs = [a["slug"] for a in feed_data2["articles"]]
    
    # The first article of the second page should be the second article of the first page (if order is consistent)
    # Or at least, the sets should be different if there are more than 2 items.
    # Since we have 3 items:
    # Page 1 (offset 0, limit 2): [Item0, Item1]
    # Page 2 (offset 1, limit 2): [Item1, Item2]
    # So Item1 should be in both, but Item0 should not be in page 2, and Item2 should not be in page 1.
    assert first_page_slugs[0] not in second_page_slugs, "First item of page 1 should not be in page 2"
    assert second_page_slugs[1] not in first_page_slugs, "Second item of page 2 should not be in page 1"
