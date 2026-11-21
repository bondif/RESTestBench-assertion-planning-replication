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
    # The response should contain the created user's public fields
    assert isinstance(data, dict)
    assert data.get("email") == email
    assert "id" in data
    return data


def _login(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": email,
            "password": password,
            "scope": "",
        },
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    return token_data["access_token"]


def _update_my_email(token: str, new_email: str) -> requests.Response:
    """Attempt to update the authenticated user's email."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json={"email": new_email},
        headers=headers,
    )


def test_cannot_change_email_to_existing_one():
    # ----- Arrange: create two distinct users -----
    pwd = "Password123!"
    user_a_email = f"user_a_{uuid.uuid4().hex[:8]}@example.com"
    user_b_email = f"user_b_{uuid.uuid4().hex[:8]}@example.com"

    user_a = _register_user(email=user_a_email, password=pwd, full_name="User A")
    user_b = _register_user(email=user_b_email, password=pwd, full_name="User B")

    # ----- Act: login as user A and try to set email to user B's email -----
    token_a = _login(email=user_a_email, password=pwd)
    resp = _update_my_email(token=token_a, new_email=user_b_email)

    # ----- Assert: the operation must be rejected -----
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
    body = resp.json()
    assert isinstance(body, dict)
    assert "detail" in body
    # The detail field should be a list of validation errors
    assert isinstance(body["detail"], list) and len(body["detail"]) > 0
    # At least one error message should mention that the email already exists
    msgs = [item.get("msg", "").lower() for item in body["detail"] if isinstance(item, dict)]
    assert any("email" in msg and ("already" in msg or "exists" in msg) for msg in msgs), (
        f"Expected an email‑already‑exists validation error, got: {body}"
    )
