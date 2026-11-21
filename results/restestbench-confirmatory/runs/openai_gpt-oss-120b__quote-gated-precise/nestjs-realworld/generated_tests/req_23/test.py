import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_str():
    return uuid.uuid4().hex[:8]


@pytest.fixture(scope="module")
def user1():
    payload = {
        "user": {
            "username": f"feedpageuser1_{_random_str()}",
            "email": f"feedpageuser1_{_random_str()}@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201
    # login to obtain token
    login_payload = {
        "user": {
            "email": payload["user"]["email"],
            "password": payload["user"]["password"],
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code in (200, 201)
    token = login_resp.json()["user"]["token"]
    return {"info": payload["user"], "token": token}


@pytest.fixture(scope="module")
def user2():
    payload = {
        "user": {
            "username": f"feedpageauthor1_{_random_str()}",
            "email": f"feedpageauthor1_{_random_str()}@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201
    # login to obtain token
    login_payload = {
        "user": {
            "email": payload["user"]["email"],
            "password": payload["user"]["password"],
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code in (200, 201)
    token = login_resp.json()["user"]["token"]
    return {"info": payload["user"], "token": token}


def test_feed_pagination(user1, user2):
    # user1 follows user2
    follow_resp = requests.post(
        f"{BASE_URL}/profiles/{user2['info']['username']}/follow",
        headers={"Authorization": f"Token {user1['token']}"},
    )
    assert follow_resp.status_code in (200, 201)

    # user2 creates 5 articles
    article_slugs = []
    for i in range(1, 6):
        article_payload = {
            "article": {
                "title": f"Article {i}",
                "description": f"Description for article {i}",
                "body": f"Body content of article {i}",
                "tagList": [],
            }
        }
        create_resp = requests.post(
            f"{BASE_URL}/articles",
            json=article_payload,
            headers={"Authorization": f"Token {user2['token']}"},
        )
        assert create_resp.status_code in (200, 201)
        # capture slug for possible later use
        article_slugs.append(create_resp.json()["article"]["slug"])

    # user1 fetches first page of feed (limit=2)
    feed_resp_1 = requests.get(
        f"{BASE_URL}/articles/feed",
        params={"limit": 2},
        headers={"Authorization": f"Token {user1['token']}"},
    )
    assert feed_resp_1.status_code == 200

    # user1 fetches second page of feed (limit=2, offset=2)
    feed_resp_2 = requests.get(
        f"{BASE_URL}/articles/feed",
        params={"limit": 2, "offset": 2},
        headers={"Authorization": f"Token {user1['token']}"},
    )
    assert feed_resp_2.status_code == 200

    # Minimal sanity checks – ensure the responses contain the expected keys
    for resp in (feed_resp_1, feed_resp_2):
        json_body = resp.json()
        assert "articles" in json_body
        assert "articlesCount" in json_body
