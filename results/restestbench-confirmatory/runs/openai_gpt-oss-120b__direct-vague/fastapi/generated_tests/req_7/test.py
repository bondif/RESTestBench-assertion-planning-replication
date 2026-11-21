import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _create_test_user(email: str, password: str) -> None:
    """Create a user via the private endpoint (no auth required)."""
    url = f"{BASE_URL}/api/v1/private/users/"
    payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    resp = requests.post(url, json=payload)
    # 200 = created, 422 = already exists – both are acceptable for the test flow
    assert resp.status_code in (200, 422), f"Unexpected status {resp.status_code} when creating user"


def _login(email: str, password: str) -> str:
    """Obtain a JWT access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {"username": email, "password": password}
    resp = requests.post(url, data=data)
    assert resp.status_code == 200, f"Login failed with status {resp.status_code}"
    json_body = resp.json()
    assert "access_token" in json_body, "Login response missing access_token"
    return json_body["access_token"]


def test_update_nonexistent_item_returns_item_not_found():
    # ----------------------------------------------------------------------
    # Arrange – create a user and obtain an auth token
    # ----------------------------------------------------------------------
    test_email = f"test_user_{uuid.uuid4().hex}@example.com"
    test_password = "StrongPass123!"
    _create_test_user(test_email, test_password)
    token = _login(test_email, test_password)
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ----------------------------------------------------------------------
    # Act – attempt to update an item that does not exist
    # ----------------------------------------------------------------------
    non_existent_id = str(uuid.uuid4())
    update_payload = {"title": "Updated title for non‑existent item"}
    update_url = f"{BASE_URL}/api/v1/items/{non_existent_id}"
    resp = requests.put(update_url, json=update_payload, headers=auth_headers)

    # ----------------------------------------------------------------------
    # Assert – the API should respond with a not‑found error
    # ----------------------------------------------------------------------
    assert resp.status_code == 404, f"Expected 404 Not Found, got {resp.status_code}"
    json_body = resp.json()
    # FastAPI typically returns {"detail": "..."} for 404 errors
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "Missing 'detail' key in error response"
    detail_msg = json_body["detail"]
    assert isinstance(detail_msg, str), "'detail' field is not a string"
    # The exact wording may vary; we only require that it mentions the item was not found
    assert "not found" in detail_msg.lower(), f"Error message does not indicate not‑found: {detail_msg}"
