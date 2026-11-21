import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )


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


def test_create_todo_missing_title_returns_validation_error():
    # Arrange: create a unique test user
    test_email = f"testuser-{uuid.uuid4()}@example.com"
    test_password = "TestPass123!"

    # Register
    reg_resp = register_user(test_email, test_password)
    assert reg_resp.status_code == 200, f"Registration failed: {reg_resp.text}"

    # Login and obtain token
    token = login_user(test_email, test_password)

    # Act: attempt to create a todo without the required 'title' field
    todo_payload = {"isComplete": False}  # title omitted intentionally
    create_resp = create_todo(token, todo_payload)

    # Assert: response is 400 Bad Request with proper validation details
    assert create_resp.status_code == 400, f"Expected 400, got {create_resp.status_code}"
    resp_json = create_resp.json()

    # Basic structure checks
    assert isinstance(resp_json, dict), "Response body is not a JSON object"
    assert "status" in resp_json, "'status' field missing in validation response"
    assert resp_json["status"] == 400, "Validation response 'status' is not 400"
    assert "errors" in resp_json, "'errors' field missing in validation response"
    errors = resp_json["errors"]
    assert isinstance(errors, dict), "'errors' is not an object"

    # Title validation error checks (case‑insensitive key handling)
    title_key = next((k for k in errors.keys() if k.lower() == "title"), None)
    assert title_key is not None, "No validation error for missing 'title' field"
    title_errors = errors[title_key]
    assert isinstance(title_errors, list) and title_errors, "'title' errors list is empty"
    expected_message = "The Title field is required."
    assert any(expected_message in msg for msg in title_errors), (
        f"Expected validation message '{expected_message}' not found in {title_errors}"
    )
