import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> None:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login(email: str, password: str) -> str:
    """Obtain an access token using the password grant."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
        timeout=5,
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Token not present in login response"
    return data["access_token"]


def _create_item(token: str, title: str, description: str) -> requests.Response:
    """Attempt to create an item with the supplied data."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": title, "description": description},
        headers=headers,
        timeout=5,
    )


def test_item_creation_rejects_description_of_256_characters():
    # Arrange: create a unique user and obtain an auth token
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    _register_user(unique_email, password)
    token = _login(unique_email, password)

    # Act: try to create an item with a description exactly 256 characters long
    title = "Test Item"
    description = "a" * 256  # 256 characters, exceeding the 255 limit
    resp = _create_item(token, title, description)

    # Assert: the API must reject the request with a 422 validation error
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
    json_body = resp.json()
    # The response should follow the HTTPValidationError schema
    assert "detail" in json_body, "Missing 'detail' in validation error response"
    assert isinstance(json_body["detail"], list), "'detail' should be a list"

    # Find the error entry that refers to the description field
    description_errors = [
        err for err in json_body["detail"]
        if err.get("loc") and ("description" in err["loc"] or err["loc"][-1] == "description")
    ]
    assert description_errors, "No validation error reported for 'description' field"

    # Verify the error message mentions the 255‑character limit
    msgs = [err.get("msg", "") for err in description_errors]
    assert any(
        "at most 255 characters" in msg.lower() for msg in msgs
    ), f"Expected max‑length message, got: {msgs}"
