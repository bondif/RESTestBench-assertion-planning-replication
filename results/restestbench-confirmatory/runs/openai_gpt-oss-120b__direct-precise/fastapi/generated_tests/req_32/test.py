import uuid
import random
import string

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    uid = uuid.uuid4().hex[:8]
    return f"user_{uid}@example.com"


def _random_password() -> str:
    # 12‑character password with letters and digits
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(12))


def _register_user(email: str, password: str) -> dict:
    """Register a user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    resp = requests.post(url, json=payload, timeout=10)
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    # Verify response shape
    assert isinstance(data, dict)
    assert "email" in data and data["email"] == email
    assert "id" in data and isinstance(data["id"], str)
    return data


def _login_user(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": email,
        "password": password,
    }
    resp = requests.post(url, data=payload, timeout=10)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    return token_data["access_token"]


def _update_my_email(token: str, new_email: str) -> requests.Response:
    """Attempt to update the authenticated user's email."""
    url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": new_email}
    return requests.patch(url, json=payload, headers=headers, timeout=10)


def test_update_user_email_conflict():
    # 1. Register first user and obtain token
    email1 = _random_email()
    password1 = _random_password()
    _register_user(email1, password1)
    token1 = _login_user(email1, password1)

    # 2. Register second user (different email)
    email2 = _random_email()
    password2 = _random_password()
    _register_user(email2, password2)

    # 3. Attempt to change first user's email to the second user's email
    resp = _update_my_email(token1, email2)

    # 4. Verify conflict response
    assert resp.status_code == 409, f"Expected 409, got {resp.status_code}: {resp.text}"
    json_body = resp.json()
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "Missing 'detail' field in error response"
    assert (
        json_body["detail"] == "User with this email already exists"
    ), f"Unexpected error detail: {json_body['detail']}"
