import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> str:
    """Register a new user and return the JWT token."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), f"User registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Response missing 'user' key"
    user = data["user"]
    for field in ("email", "username", "token"):
        assert field in user, f"User object missing '{field}'"
        assert isinstance(user[field], str), f"User field '{field}' is not a string"
    assert user["username"] == username
    assert user["email"] == email
    return user["token"]


def create_article(token: str, title: str, description: str, body: str) -> str:
    """Create an article and return its slug."""
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers=headers,
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.text}"
    data = resp.json()
    # UnwrappedArticleResponse returns fields directly, including slug
    for field in ("slug", "title", "description", "body"):
        assert field in data, f"Response missing '{field}'"
        assert isinstance(data[field], str), f"Field '{field}' is not a string"
    assert data["title"] == title
    return data["slug"]


def get_articles_by_author(author: str) -> dict:
    """Retrieve articles filtered by author username."""
    resp = requests.get(f"{BASE_URL}/articles", params={"author": author})
    assert resp.status_code == 200, f"Fetching articles failed: {resp.text}"
    data = resp.json()
    assert "articles" in data and "articlesCount" in data, "Missing expected keys"
    assert isinstance(data["articles"], list), "'articles' is not a list"
    assert isinstance(data["articlesCount"], int), "'articlesCount' is not an int"
    return data


def test_author_article_relationship():
    # ----- Setup users -----
    user1 = {
        "username": "articleauthor1",
        "email": "articleauthor1@test.com",
        "password": "pass123",
    }
    user2 = {
        "username": "articleauthor2",
        "email": "articleauthor2@test.com",
        "password": "pass123",
    }

    token1 = register_user(**user1)
    token2 = register_user(**user2)

    # ----- Create articles -----
    title1 = "User1 Article"
    title2 = "User2 Article"

    slug1 = create_article(
        token=token1,
        title=title1,
        description="Description for User1",
        body="Body for User1",
    )
    slug2 = create_article(
        token=token2,
        title=title2,
        description="Description for User2",
        body="Body for User2",
    )

    # Ensure slugs are non‑empty strings
    assert isinstance(slug1, str) and slug1
    assert isinstance(slug2, str) and slug2
    assert slug1 != slug2, "Slugs should be unique per article"

    # ----- Verify filtering by author -----
    # Author 1
    data1 = get_articles_by_author(user1["username"])
    assert data1["articlesCount"] == 1, "Author1 should have exactly one article"
    assert len(data1["articles"]) == 1, "Author1 articles list length mismatch"
    article1 = data1["articles"][0]
    assert article1["title"] == title1, "Author1 article title mismatch"
    assert article1["author"]["username"] == user1["username"], "Author1 username mismatch"

    # Author 2
    data2 = get_articles_by_author(user2["username"])
    assert data2["articlesCount"] == 1, "Author2 should have exactly one article"
    assert len(data2["articles"]) == 1, "Author2 articles list length mismatch"
    article2 = data2["articles"][0]
    assert article2["title"] == title2, "Author2 article title mismatch"
    assert article2["author"]["username"] == user2["username"], "Author2 username mismatch"
