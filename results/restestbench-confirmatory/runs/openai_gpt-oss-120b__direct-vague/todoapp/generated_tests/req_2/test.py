import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "accessToken" in data, "accessToken missing in login response"
    return data["accessToken"]


def create_todo(token: str, payload: dict) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"}
    return requests.post(
        f"{BASE_URL}/todos",
        json=payload,
        headers=headers,
        timeout=5,
    )


def test_create_todo_without_title_returns_validation_error():
    # Arrange: create a unique test user and obtain a JWT
    test_email = f"test_user_{uuid.uuid4().hex}@example.com"
    test_password = "TestPassword123!"
    register_user(test_email, test_password)
    token = login_user(test_email, test_password)

    # Act: attempt to create a todo without the required "title" field
    response = create_todo(token, payload={})  # empty payload -> missing title

    # Assert: API returns 400 with proper validation problem details
    assert response.status_code == 400, f"Expected 400, got {response.status_code}: {response.text}"
    json_body = response.json()
    # Basic schema checks
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    # Required fields in ValidationProblemDetails
    for field in ("type", "title", "status", "errors"):
        assert field in json_body, f"Missing field '{field}' in validation error response"
    # Specific values
    assert json_body["status"] == 400, "Status field in body is not 400"
    assert isinstance(json_body["errors"], dict), "'errors' field is not an object"
    # Title validation error should be present
    assert "title" in json_body["errors"], "No validation error for missing 'title'"
    title_errors = json_body["errors"]["title"]
    assert isinstance(title_errors, list) and title_errors, "'title' errors is not a non‑empty list"
    # At least one error message should mention the missing title
    assert any(
        "required" in msg.lower() or "title" in msg.lower() for msg in title_errors
    ), f"Unexpected title error messages: {title_errors}"
