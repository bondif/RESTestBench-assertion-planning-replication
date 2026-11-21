import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User") -> None:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login(email: str, password: str) -> str:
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
    data = resp.json()
    assert "access_token" in data, "access_token missing in login response"
    return data["access_token"]


def _create_item(token: str, title: str, description: str | None = None) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    return requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)


def test_item_creation_rejects_title_longer_than_255_characters():
    # Arrange: create a fresh user and obtain an auth token
    test_email = f"test-{uuid.uuid4()}@example.com"
    test_password = "StrongPass123!"
    _register_user(test_email, test_password)
    token = _login(test_email, test_password)

    # Act: attempt to create an item with a 256‑character title
    long_title = "a" * 256
    response = _create_item(token, title=long_title, description="Too long title test")

    # Assert: API must reject the request with a 422 validation error
    assert response.status_code == 422, f"Expected 422, got {response.status_code}: {response.text}"
    json_body = response.json()
    # The response should follow the HTTPValidationError schema
    assert isinstance(json_body, dict), "Response is not a JSON object"
    assert "detail" in json_body, "'detail' field missing in validation error response"
    assert isinstance(json_body["detail"], list), "'detail' is not a list"

    # Find the validation error concerning the title field
    title_errors = [
        err for err in json_body["detail"]
        if isinstance(err, dict)
        and err.get("loc") == ["body", "title"]
    ]
    assert title_errors, "No validation error for 'title' field found"
    title_error = title_errors[0]
    # The error message should mention the 255‑character limit
    assert "title" in title_error.get("msg", "").lower(), "Error message does not reference 'title'"
    assert "255" in title_error.get("msg", ""), "Error message does not mention the 255 character limit"
