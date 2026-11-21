import time
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_articles_ordered_by_created_desc():
    # Create user1
    user_payload = {
        "user": {
            "username": "orderuser1",
            "email": "orderuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    assert resp.status_code == 201, f"Failed to create user: {resp.text}"
    token = resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create article1
    article1_payload = {
        "article": {
            "title": "First Article",
            "description": "desc1",
            "body": "body1"
        }
    }
    resp1 = requests.post(f"{BASE_URL}/articles", json=article1_payload, headers=headers)
    assert resp1.status_code == 201, f"Failed to create article1: {resp1.text}"

    time.sleep(1)

    # Create article2
    article2_payload = {
        "article": {
            "title": "Second Article",
            "description": "desc2",
            "body": "body2"
        }
    }
    resp2 = requests.post(f"{BASE_URL}/articles", json=article2_payload, headers=headers)
    assert resp2.status_code == 201, f"Failed to create article2: {resp2.text}"

    time.sleep(1)

    # Create article3
    article3_payload = {
        "article": {
            "title": "Third Article",
            "description": "desc3",
            "body": "body3"
        }
    }
    resp3 = requests.post(f"{BASE_URL}/articles", json=article3_payload, headers=headers)
    assert resp3.status_code == 201, f"Failed to create article3: {resp3.text}"

    # GET /api/articles
    resp = requests.get(f"{BASE_URL}/articles")
    assert resp.status_code == 200, f"Failed to get articles: {resp.text}"
    data = resp.json()
    articles = data["articles"]

    # Verify the articles array is ordered by created timestamp in descending order (newest first).
    # Articles with identical timestamps (to the second) may have undefined relative ordering.
    # We check that for any two articles where the created timestamps differ by more than 0 seconds,
    # the one with the later timestamp appears earlier in the list.
    # Since we created them with 1 second delays, their timestamps should be distinct at second precision.
    # We'll parse the created timestamps and verify non-increasing order.
    
    from datetime import datetime
    
    def parse_ts(ts_str):
        # Handle ISO format with Z
        if ts_str.endswith('Z'):
            ts_str = ts_str[:-1] + '+00:00'
        return datetime.fromisoformat(ts_str)
    
    timestamps = [parse_ts(a['created']) for a in articles]
    
    # Check descending order
    for i in range(len(timestamps) - 1):
        assert timestamps[i] >= timestamps[i+1], \
            f"Articles not in descending order by created timestamp: {timestamps[i]} < {timestamps[i+1]}"
