```python
import re
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login(username: str, password: str) -> str:
    """Return an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    # The endpoint returns JSON with an "access_token" field.
    return resp.json().get("access_token", "")


def _create_user(token: str, email: str, password: str) -> None:
    """Create a regular user using the superuser token."""
    requests.post(
        f"{BASE_URL}/api/v1/users/",
        json={
            "email": email,
            "password": password,
            "is_active": True,
            "is_superuser": False,
            "full_name": "Test User",
        },
        headers={"Authorization": f"Bearer {token}"},
    )


def _request_password_recovery_html(token: str, email: str) -> str:
    """Request the password‑recovery HTML and return its raw content."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/password-recovery-html-content/{email}",
        headers={"Authorization": f"Bearer {token}"},
    )
    return resp.text


def _extract_reset_token(html: str) -> str:
    """
    Very loosely extract a token from the HTML.
