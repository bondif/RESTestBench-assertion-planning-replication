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
    assert resp.status_code == 201, "user registration should succeed"


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT token."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    assert resp.status_code in (200, 201), "login should succeed"
    data = resp.json()
    return data["user"]["token"]


def _create_article(token: str, title: str, description: str, body: str) -> str:
    """Create an article and return its slug."""
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": [],
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    assert resp.status_code in (200, 201), "article creation should succeed"
    data = resp.json()
    return data["article"]["slug"]


def test_filter_articles_by_author():
    """
    Verify that filtering articles by author returns only articles authored by that user.
    """
    # ----------------------------------------------------------------------
    # Setup: create two distinct users and one article for each.
    # ----------------------------------------------------------------------
    pwd = "Password123!"

    # User A (the author we will filter by)
    user_a_name = f"user-a-{uuid.uuid4().hex[:8]}"
    user_a_email = f"{user_a_name}@example.com"
    _register_user(user_a_name, user_a_email, pwd)
    token_a = _login_user(user_a_email, pwd)

    # User B (different author)
    user_b_name = f"user-b-{uuid.uuid4().hex[:8]}"
    user_b_email = f"{user_b_name}@example.com"
    _register_user(user_b_name, user_b_email, pwd)
    token_b = _login_user(user_b_email, pwd)

    # Create an article for each user
    slug_a = _create_article(
        token=token_a,
        title="Article by A",
        description="Desc A",
        body="Body A",
    )
    slug_b = _create_article(
        token=token_b,
        title="Article by B",
        description="Desc B",
        body="Body B",
    )

    # ----------------------------------------------------------------------
    # Exercise: request articles filtered by author = user_a_name
    # ----------------------------------------------------------------------
    params = {"author": user_a_name}
    resp = requests.get(f"{BASE_URL}/articles", params=params)

    # ----------------------------------------------------------------------
    # Assertions (the only authority is the planned assertion about filtering)
    # ----------------------------------------------------------------------
    assert resp.status_code == 200, "filter request should succeed"
    data = resp.json()
    assert "articles" in data, "response must contain 'articles' field"

    articles = data["articles"]
    # At least the article we created for user A should be present
    assert any(article["slug"] == slug_a for article in articles), "author's article should appear"

    # Every returned article must be authored by user A
    for article in articles:
        author = article.get("author", {})
        assert author.get
