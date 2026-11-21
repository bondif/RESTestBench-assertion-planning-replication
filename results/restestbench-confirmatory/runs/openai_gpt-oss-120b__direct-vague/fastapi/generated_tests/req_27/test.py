import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    # Ensure the response matches the UserPublic schema (minimal check)
    assert "email" in data and data["email"] == email
    assert "id" in data
    return data


def _login_user(email: str, password: str) -> str:
    """Obtain an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data
    return token_data["access_token"]


def _attempt_create_user(token: str, email: str, password: str, full_name: str) -> requests.Response:
    """Try to create a new user using the protected /users/ endpoint."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": email, "password": password, "full_name": full_name}
    return requests.post(f"{BASE_URL}/api/v1/users/", json=payload, headers=headers)


def test_normal_user_cannot_create_user():
    # 1. Create a normal (non‑superuser) account
    normal_email = f"normal_{uuid.uuid4().hex[:8]}@example.com"
    normal_password = "StrongPass123!"
    normal_full_name = "Normal User"
    _register_user(normal_email, normal_password, normal_full_name)

    # 2. Log in as the normal user and obtain a token
    token = _login_user(normal_email, normal_password)

    # 3. Attempt to create another user with the normal user's token
    new_user_email = f"new_{uuid.uuid4().hex[:8]}@example.com"
    new_user_password = "AnotherPass123!"
    new_user_full_name = "New User"
    resp = _attempt_create_user(token, new_user_email, new_user_password, new_user_full_name)

    # 4. Verify that creation is forbidden for a normal user
    # The FastAPI template raises HTTP 400 with a privilege error message.
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}: {resp.text}"
    json_body = resp.json()
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "Missing 'detail' in error response"
    # The exact message may vary; we check that it mentions privileges or permissions
    detail_msg = json_body["detail"]
    assert isinstance(detail_msg, str), "'detail' field is not a string"
    assert (
        "privilege" in detail_msg.lower() or "permission" in detail_msg.lower()
    ), f"Unexpected error message: {detail_msg}"
