```python
import time
from datetime import datetime

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _parse_iso(ts: str) -> datetime:
    """Parse ISO‑8601 timestamps returned by the API (strip trailing Z)."""
    return datetime.fromisoformat(ts.rstrip("Z"))


def test_article_timestamp_before_update_hook():
    # ----------------------------------------------------------------------
    # 1. Register a new user (username: timestampuser1)
    # ----------------------------------------------------------------------
    register_payload = {
        "user": {
            "username": "timestampuser1",
            "email": "timestampuser1@test.com",
            "password": "pass123",
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code == 201, f"User registration failed: {reg_resp.text}"
    reg_data = reg_resp.json()
    assert "user" in reg_data, "Response missing 'user' key"
    token = reg_data["user"].get("token")
    assert isinstance(token, str) and token, "Token not present in registration response"

    auth_headers = {"Authorization": f"Token {token}"}

    # ----------------------------------------------------------------------
    # 2. Create an article with title 'Timestamp Test Article'
    # ----------------------------------------------------------------
