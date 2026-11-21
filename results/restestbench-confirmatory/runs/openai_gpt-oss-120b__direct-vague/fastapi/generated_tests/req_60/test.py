import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _create_user(email: str, password: str, full_name: str) -> None:
    """Create a user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"User creation failed: {resp.text}"


def _login(email: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Token not present in login response"
    return data["access_token"]


def test_get_item_invalid_uuid_rejects():
    # ----- Arrange -----------------------------------------------------------
    # create a unique test user
    test_email = f"test-{uuid.uuid4()}@example.com"
    test_password = "StrongPass123!"
    test_full_name = "Test User"

    _create_user(test_email, test_password, test_full_name)
    token = _login(test_email, test_password)

    headers = {"Authorization": f"Bearer {token}"}
    invalid_id = "not-a-uuid"

    # ----- Act ---------------------------------------------------------------
    resp = requests.get(f"{BASE_URL}/api/v1/items/{invalid_id}", headers=headers)

    # ----- Assert ------------------------------------------------------------
    # FastAPI should return 422 Unprocessable Entity for an invalid UUID
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"

    json_body = resp.json()
    # The response must follow the HTTPValidationError schema
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "'detail' field missing in validation error response"
    detail = json_body["detail"]
    assert isinstance(detail, list) and len(detail) > 0, "'detail' must be a non‑empty list"

    # At least one error should point to the path parameter 'id' and indicate a UUID format issue
    matching_errors = [
        err
        for err in detail
        if isinstance(err, dict)
        and err.get("loc") == ["path", "id"]
        and "uuid" in err.get("msg", "").lower()
    ]
    assert matching_errors, f"No UUID validation error found in detail: {detail}"
