import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )


def _login_user(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=5,
    )


def _update_todo(token: str, todo_id: int, payload: dict) -> requests.Response:
    headers = {"Authorization": f"Bearer {token}"}
    return requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=payload,
        headers=headers,
        timeout=5,
    )


def test_update_nonexistent_todo_returns_404():
    # Arrange: create a unique test user
    test_email = f"test_{uuid.uuid4().hex}@example.com"
    test_password = "Password123!"

    # Register
    reg_resp = _register_user(test_email, test_password)
    assert reg_resp.status_code == 200, f"Register failed: {reg_resp.text}"

    # Login
    login_resp = _login_user(test_email, test_password)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not JSON"
    assert "accessToken" in login_json, "accessToken missing in login response"
    token = login_json["accessToken"]
    assert isinstance(token, str) and token, "accessToken is empty"

    # Act: attempt to update a non‑existent todo
    todo_id = 99999
    todo_payload = {"id": todo_id, "title": "Test", "isComplete": False}
    update_resp = _update_todo(token, todo_id, todo_payload)

    # Assert: API should respond with 404 Not Found
    assert update_resp.status_code == 404, (
        f"Expected 404 Not Found, got {update_resp.status_code}. "
        f"Response body: {update_resp.text}"
    )
    # Optional: verify response is JSON (common for error bodies)
    try:
        body = update_resp.json()
        assert isinstance(body, dict), "Error response is not a JSON object"
    except ValueError:
        # If not JSON, that's acceptable as long as status code is correct
        pass
