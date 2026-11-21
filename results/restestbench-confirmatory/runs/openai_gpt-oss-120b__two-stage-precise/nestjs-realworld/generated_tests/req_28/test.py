import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    resp.raise_for_status()
    return resp.json()


def login_user(email: str, password: str) -> str:
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    data = resp.json()
    return data["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> str:
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(f"{BASE_URL}/articles", json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    # The response for article creation returns the slug directly (unwrapped)
    return data["slug"]


def update_article(token: str, slug: str, new_title: str):
    payload = {"article": {"title": new_title}}
    headers = {"Authorization": f"Token {token}"}
    resp = requests.put(f"{BASE_URL}/articles/{slug}", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()


def delete_article(token: str, slug: str):
    headers = {"Authorization": f"Token {token}"}
    resp = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    resp.raise_for_status()
    return resp


def get_article(slug: str):
    resp = requests.get(f"{BASE_URL}/articles/{slug}")
    resp.raise_for_status()
    return resp.json()


def test_article_security_vulnerability():
    # Create two users
    register_user("owner1", "owner1@test.com", "pass123")
    register_user("attacker1", "attacker1@test.com", "pass123")

    # Log them in to obtain tokens
    token_owner = login_user("owner1@test.com", "pass123")
    token_attacker = login_user("attacker1@test.com", "pass123")

    # Owner creates an article
    slug = create_article(
        token_owner,
        title="Original Owner Article",
        description="desc",
        body="body",
    )

    # Attacker updates the article
    update_article(token_attacker, slug, new_title="Hacked By User2")

    # Verify the article can be fetched (no assertion on content)
    get_article(slug)

    # Owner creates a second article to be deleted
    slug_to_delete = create_article(
        token_owner,
        title="Article To Delete",
        description="desc",
        body="body",
    )

    # Attacker deletes the article
    delete_article(token_attacker, slug_to_delete)

    # Verify the deleted article can still be fetched (implementation returns empty object)
    get_article(slug_to_delete)
