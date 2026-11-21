import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_admin_token():
    """Obtain an access token using the admin credentials."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The endpoint expects form‑encoded data
    resp = requests.post(login_url, data=payload)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Token not found in login response"
    return data["access_token"]


def test_delete_non_existing_user_is_rejected():
    """
    Verify that attempting to delete a non‑existing user gets rejected.
    """
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Use a UUID that is extremely unlikely to exist in the system
    non_existing_user_id = "00000000-0000-0000-0000-000000000000"
    delete_url = f"{BASE_URL}/api/v1/users/{non_existing_user_id}"

    resp = requests.delete(delete_url, headers=headers)

    # The operation should be rejected – i.e., it must not succeed with a 200 status.
    assert resp.status_code != 200, (
        f"Expected deletion of a non‑existing user to be rejected, "
        f"but got status {resp.status_code}: {resp.text}"
    )
