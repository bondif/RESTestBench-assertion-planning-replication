import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def _register_user():
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "password123"
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"Failed to register user: {resp.text}"
    return resp.json()["user"]["token"]


def _create_article(token, title, description, body, tag_list):
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={"article": {"title": title, "description": description, "body": body, "tagList": tag_list}},
    )
    assert resp.status_code == 201, f"Failed to create article: {resp.text}"
    return resp.json()


def test_article_filtering_by_tag():
    token = _register_user()

    unique_tag = f"unique_tag_{uuid.uuid4().hex[:8]}"
    other_tag = f"other_tag_{uuid.uuid4().hex[:8]}"

    # Create an article with the unique tag
    article1 = _create_article(
        token,
        title=f"Article with {unique_tag}",
        description="Test article 1",
        body="Body of article 1",
        tag_list=[unique_tag],
    )

    # Create an article with a different tag
    article2 = _create_article(
        token,
        title=f"Article with {other_tag}",
        description="Test article 2",
        body="Body of article 2",
        tag_list=[other_tag],
    )

    # Test 1: GET /api/articles with a valid tag query parameter returns only articles that contain that tag in their tagList.
    resp = requests.get(f"{BASE_URL}/articles", params={"tag": unique_tag})
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    articles = data["articles"]
    for article in articles:
        assert unique_tag in article["tagList"], f"Article {article['slug']} does not contain tag {unique_tag}"

    # Test 2: GET /api/articles with a tag query parameter that does not match any article returns an empty articles array.
    non_existent_tag = f"non_existent_{uuid.uuid4().hex[:8]}"
    resp = requests.get(f"{BASE_URL}/articles", params={"tag": non_existent_tag})
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert data["articles"] == [], f"Expected empty articles array, got {data['articles']}"

    # Test 3: GET /api/articles without a tag query parameter returns articles regardless of their tags.
    resp = requests.get(f"{BASE_URL}/articles")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    articles = data["articles"]
    # We should at least see the two articles we created
    slugs = [a["slug"] for a in articles]
    assert article1["slug"] in slugs, f"Article 1 slug {article1['slug']} not found in unfiltered results"
    assert article2["slug"] in slugs, f"Article 2 slug {article2['slug']} not found in unfiltered results"

    # Test 4: The articlesCount in the response of GET /api/articles with a tag filter matches the number of articles returned in the articles array.
    resp = requests.get(f"{BASE_URL}/articles", params={"tag": unique_tag})
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert data["articlesCount"] == len(data["articles"]), (
        f"articlesCount {data['articlesCount']} does not match len(articles) {len(data['articles'])}"
    )
