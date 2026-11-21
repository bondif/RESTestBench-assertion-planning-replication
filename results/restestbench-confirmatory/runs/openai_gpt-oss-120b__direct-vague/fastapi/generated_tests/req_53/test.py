import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"
    data = resp.json()
    assert "email" in data and "id" in data
    return data


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data
    return token_data["access_token"]


def _create_item(token: str, payload: dict) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"}
    return requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)


def test_create_item_empty_title_is_rejected():
    # Arrange: create a fresh user and obtain an auth token
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"

    _register_user(unique_email, password, full_name)
    access_token = _login_user(unique_email, password)

    # Act: attempt to create an item with an empty title
    payload = {"title": "", "description": "A description that is fine"}
    response = _create_item(access_token, payload)

    # Assert: the API must reject the request with a 422 validation error
    assert response.status_code == 422, f"Expected 422, got {response.status_code}: {response.text}"
    json_body = response.json()
    assert "detail" in json_body, "Response missing 'detail' field for validation errors"
    assert isinstance(json_body["detail"], list) and json_body["detail"], "'detail' should be a non‑empty list"

    # At least one validation error should refer to the 'title' field and mention the minimum length constraint
    title_errors = [
        err for err in json_body["detail"]
        if isinstance(err, dict)
        and any(loc == "title" for loc in err.get("loc", []))
        and "ensure this value has at least 1 characters" in err.get("msg", "").lower()
    ]
    assert title_errors, f"No validation error for empty title found in {json_body['detail']}"
