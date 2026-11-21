```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def test_normal_user_cannot_delete_another_user():
    # ---------- Register first (normal) user ----------
    user1_email = _random_email()
    user1_password = "Password123!"
    user1_full_name = "User One"
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": user1_email,
            "password": user1_password,
            "full_name": user1_full_name,
        },
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    user1_data = resp.json()
    assert isinstance(user1_data, dict)
    assert "id" in user1_data and isinstance(user1_data["id"], str)
    assert user1_data.get("email") == user1_email

    # ---------- Authenticate first user ----------
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": user1_email, "password": user1_password},
    )
    assert token_resp.status_code == 200, f"Login failed: {token_resp.text}"
    token_data = token_resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    assert token_data.get("token_type", "bearer") == "bearer"
    user1_token = token_data["access_token"]

    # ---------- Register second (normal) user ----------
    user2_email = _random_email()
    user2_password = "Password123!"
    user2_full_name = "User Two"
    resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "
