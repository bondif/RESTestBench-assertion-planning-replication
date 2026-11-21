```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture
def client():
    """Simple requests session fixture."""
    with requests.Session() as s:
        yield s


def test_superuser_password_reset_flow(client):
    # ------------------------------------------------------------------
    # 1. Create a new user (no auth required – uses the private endpoint)
    # ------------------------------------------------------------------
    new_user_email = f"user-{uuid.uuid4()}@example.com"
    new_user_password = "InitialPass123!"
    create_user_payload = {
        "email": new_user_email,
        "password": new_user_password,
        "full_name": "Test User",
    }
    create_resp = client.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=create_user_payload,
    )
    # Structural pre‑condition: the user creation endpoint should return JSON.
    assert create_resp.headers.get("Content-Type", "").startswith("application/json")

    # ------------------------------------------------------------------
    # 2. Authenticate as the superuser to obtain an access token
    # ------------------------------------------------------------------
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = client.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
    )
    login_json = login_resp.json()
    # Structural pre‑condition: the token response must contain an access token.
    assert "access_token" in login_json
    superuser_token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {superuser_token}"}

    # ------------------------------------------------------------------
    # 3. Request the password‑recovery HTML content for the new user
    # ------------------------------------------------------------------
    recovery_resp = client.post(
        f"{BASE_URL}/api/v1/password-recovery-html-content/{new_user_email}",
        headers=auth_headers,
    )
    # Structural pre‑condition: the response should be HTML (text).
    assert recovery_resp.headers.get("Content-Type", "").startswith("text/html")
    html_content = recovery_resp.text

    # ------------------------------------------------------------------
    # 4. Extract a reset token from the HTML (very naive extraction)
    # ------------------------------------------------------------------
    # The actual format is unknown; we simply take the first word that looks
    # like a token (a sequence of non‑whitespace characters).
    token_candidate = html_content.strip().split()[0] if html_content.strip() else ""
    # Ensure we have *some* token string to send forward.
    assert token_candidate

    # ------------------------------------------------------------------
    # 5. Submit the password reset request with the extracted token
    # ------------------------------------------------------------------
    new_password = "NewPass123!"
    reset_payload = {
        "token": token_candidate,
        "new_password": new_password,
    }
    reset_resp = client.post(
        f"{BASE_URL}/api/v1/reset-password/",
        json=reset_payload,
    )
    # Structural pre‑condition: the reset endpoint returns JSON.
    assert reset_resp.headers.get
