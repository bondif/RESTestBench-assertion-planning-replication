```python
import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"
    return resp.json()["user"]


def _create_article(token: str, title: str, description: str, body: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={"article": {"title": title, "description": description, "body": body}},
    )
    assert resp.status_code == 201, f"Expected 201, got {resp.status_code}: {resp.text}"
    return resp.json()


def test_article_filtering_by_author():
    # Generate unique identifiers to avoid conflicts
    suffix = uuid.uuid4().hex[:8]
    author_username = f"author_{suffix}"
    other_username = f"other_{suffix}"
    author_email = f"author_{suffix}@example.com"
    other_email = f"other_{suffix}@example.com"
    password = "password123"

    # Register two users
    author_user = _register_user(author_username, author_email, password)
    other_user = _register_user(other_username, other_email, password)

    author_token = author_user["token"]
    other_token = other_user["token"]

    # Create an article by the author
    article1 = _create_article(author_token, f"Article 1 {suffix}", "Desc 1", "Body 1")
    article2 = _create_article(author_token, f"Article 2 {suffix}", "Desc 2", "Body 2")
    article3 = _create_article(other_token, f"Article 3 {suffix}", "Desc 3", "Body 3")

    # Test 1: GET /articles with author query parameter returns only articles by that author
    resp = requests.get(f"{BASE_URL}/articles", params={"author": author_username})
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert "articles" in data, "Response missing 'articles' key"
    assert "articlesCount" in data, "Response missing 'articlesCount' key"
    assert isinstance(data["articles"], list), "'articles' should be a list"
    assert isinstance(data["articlesCount"], int), "'articlesCount' should be an integer"

    # Verify all returned articles are by the requested author
    for article in data["articles"]:
        assert "author" in article, "Article missing 'author' field"
        assert "username" in article["author"], "Author missing 'username' field"
        assert article["author"]["username"] == author_username, (
            f"Expected author '{author_username}', got '{article['author']['username']}'"
        )

    # Verify that articles by the other user are excluded
    other_slugs = {article3["slug"]}
    returned_slugs = {a["slug"] for a in data["articles"]}
    assert not (returned_slugs & other_slugs), "Articles by other users should be excluded"

    # Verify that the author's articles are present
    author_slugs = {article1["slug"], article2["slug"]}
    assert author_slugs.issubset(returned_slugs), "Author's articles should be present"

    # Test 2: GET /articles with a username that has no articles returns empty list
    no_articles_username = f"no_articles_{suffix}"
    resp = requests.get(f"{BASE_URL}/articles", params={"author": no_articles_username})
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert "articles" in data, "Response missing 'articles' key"
    assert "articlesCount" in data, "Response missing 'articlesCount' key"
    assert data["articles"] == [], f"Expected empty articles list, got {data['articles']}"
    assert data["articlesCount"] == 0, f"Expected articlesCount 0, got {data['articlesCount']}"

    # Test 3: GET /articles with a non-existent username returns empty list
    non_existent_username = f"non_existent_{suffix}"
    resp = requests.get(f"{BASE_URL}/articles", params={"author": non_existent_username})
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert "articles" in data, "Response missing 'articles' key"
    assert "articlesCount" in data, "Response missing 'articlesCount' key"
    assert data["articles"] == [], f"Expected empty articles list, got {data['articles']}"
    assert data["articlesCount"] == 0, f"Expected articlesCount 0, got {data['articlesCount']}"

    # Test 4: GET /articles with author and limit parameter returns at most the specified number
    resp = requests.get(f"{BASE_URL}/articles", params={"author": author_username, "limit": 1})
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert "articles" in data, "Response missing 'articles' key"
    assert "articlesCount" in data, "Response missing 'articlesCount' key"
    assert len(data["articles"]) <= 1, f"Expected at most 1 article, got {len(data['articles'])}"
    for article in data["articles"]:
        assert article["author"]["username"] == author_username, (
            f"Expected author '{author_username}', got '{article['author']['username']}'"
        )

    # Test 5: GET /articles with author and offset parameter skips the specified number
    # First, get all articles by the author to know the total count
    resp_all = requests.get(f"{BASE_URL}/articles", params={"author": author_username})
    assert resp_all.status_code == 200
    all_articles = resp_all.json()["articles"]
    total_count = len(all_articles)

    if total_count > 1:
        offset = 1
        resp = requests.get
