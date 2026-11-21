```python
import uuid

import pytest
import requests


@pytest.mark.parametrize(
    "base_url",
    ["http://localhost:3000/api"],
)
def test_article_security_vulnerability(base_url):
    # ----------------------------------------------------------------------
    # Helper functions
    # ----------------------------------------------------------------------
    def register_user(username: str, email: str, password: str) -> dict:
        payload = {"user": {"username": username, "email": email, "password": password}}
        resp = requests.post(f"{base_url}/users", json=payload)
        assert resp.status_code == 201, f"User registration failed: {resp.text}"
        data = resp.json()
        assert "user" in data and "token" in data["user"]
        return data["user"]

    def login_user(email: str, password: str) -> str:
        payload = {"user": {"email": email, "password": password}}
        resp = requests.post(f"{base_url}/users/login", json=payload)
        assert resp.status_code in (200, 201), f"Login failed: {resp.text}"
        data = resp.json()
        assert "user" in data and "token" in data["user"]
        return data["user"]["token"]

    def create_article(token: str, title: str, description: str = "desc", body: str = "body") -> dict:
        payload = {"article": {"title": title, "description": description, "body": body}}
        headers = {"Authorization": f"Token {token}"}
        resp = requests.post(f"{base_url}/articles", json=payload, headers=headers)
        assert resp.status_code == 201, f"Article creation failed: {resp.text}"
        data = resp.json()
        # UnwrappedArticleResponse returns fields directly, including slug
        for field in ("slug", "title", "description", "body"):
            assert field in data, f"Missing field '{field}' in article creation response"
        return data

    def get_article(slug: str, token: str = None) -> dict:
        headers = {}
        if token:
            headers["Authorization"] = f"Token {token}"
        resp = requests.get(f"{base_url}/articles/{slug}", headers=headers)
        assert resp.status_code == 200, f"GET article failed: {resp.text}"
        return resp.json()

    def update_article(token: str
