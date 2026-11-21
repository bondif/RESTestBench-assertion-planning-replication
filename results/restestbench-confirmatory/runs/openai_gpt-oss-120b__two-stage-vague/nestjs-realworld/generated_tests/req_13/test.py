```python
import uuid
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> None:
    """Register a new user."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    resp.raise_for_status()  # ensure registration succeeded


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT token (without the 'Token ' prefix)."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str) -> dict:
    """Create an article and return the parsed JSON response."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # UnwrappedArticleResponse


def test_article_filter_by_author():
    """
    Verify article filtering by author works correctly.

    Steps:
    1. Register two distinct users (authorA and authorB).
    2. Log them in to obtain JWT tokens.
    3. AuthorA creates a single article.
    4. AuthorB creates a single article (to ensure it does not appear in authorA's filter).
    5. GET /articles?author=authorA and assert:
       - HTTP 200.
       - The created article by authorA is present.
       - No article authored by authorB is present.
       - articlesCount equals the number of articles authored by authorA (1).
       - Every returned article's author.username matches authorA's username.
    """

    # ----------------------------------------------------------------------
    # 1. Register two users with unique usernames/emails
    # ----------------------------------------------------------------------
    pwd = "Password123!"
    author_a_username = f"authorA_{uuid.uuid4().hex[:8]}"
    author_b_username = f"authorB_{uuid.uuid4().hex[:8]}"
    author_a_email = f"{author_a_username}@example.com"
    author_b_email = f"{author_b_username}@example.com"

    _register_user(author_a_username, author_a_email, pwd)
    _register_user(author_b_username, author_b_email, pwd)

    # ----------------------------------------------------------------------
    # 2. Log in both users
    # ----------------------------------------------------------------------
    token_a = _login_user(author_a_email, pwd)
    token_b = _login_user(author_b_email, pwd)

    # ----------------------------------------------------------------------
    # 3. AuthorA creates an article
    # ----------------------------------------------------------------------
    article_a_title = f"Test Article A {uuid.uuid4().hex[:6]}"
    article_a_desc = "Description A"
    article_a_body = "Body content A"
    article_a_resp = _create_article(token_a, article_a_title, article_a_desc, article_a_body)

    # ----------------------------------------------------------------------
    # 4. AuthorB creates an article (to verify it is filtered out)
    # ----------------------------------------------------------------------
    article_b_title = f"Test Article B {uuid.uuid4().hex[:6]}"
    article_b_desc = "Description B"
    article_b_body = "Body content B"
    _create_article(token_b, article_b_title, article_b_desc, article_b_body)

    # ----------------------------------------------------------------------
    # 5. GET articles filtered by authorA
    # ----------------------------------------------------------------------
    params = {"author": author_a_username}
    resp = requests.get(f"{BASE_URL}/articles", params=params)
    assert resp.status_code == 200, f"Expected 200 OK, got {resp.status_code}"

    data = resp.json()
    # Assertion: articlesCount equals number of articles authored by authorA (1)
    assert data["articlesCount"] == 1, (
        f"Expected articlesCount 1
