```python
import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed for {email}"
    data = resp.json()
    assert "access_token" in data, "access_token missing in login response"
    return data["access_token"]


def test_user_deletion_cascades_items():
    # ---------- 1. Create a regular user ----------
    user_email = f"test_{uuid.uuid4().hex}@example.com"
    user_password = "TestPass123"
    signup_payload = {
        "
