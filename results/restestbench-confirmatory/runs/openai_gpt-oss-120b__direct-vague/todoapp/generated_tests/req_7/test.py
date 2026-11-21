import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Login response is not a JSON object"
    assert "accessToken" in data, "accessToken missing in login response"
    token = data["accessToken"]
    assert isinstance(token, str) and token, "accessToken is not a non‑empty string"
    return token


def test_delete_nonexistent_todo():
    # Arrange: create a unique user and obtain a JWT
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"
    _register_user(email, password)
    token = _login_user(email, password)

    # Act: attempt to delete a todo that does not exist
    non_existent_id = 99999
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{non_existent_id}",
        headers={"Authorization": f"Bearer {token}"},
        timeout=5,
    )

    # Assert: API should respond with 404 Not Found
    assert delete_resp.status_code == 404, (
        f"Expected 404 when deleting non‑existent todo, got {delete_resp.status_code}: "
        f"{delete_resp.text}"
    )
    # Optional: verify response is JSON (even if empty) and contains expected fields if any
    if delete_resp.headers.get("Content-Type", "").startswith("application/json"):
        try:
            body = delete_resp.json()
            assert isinstance(body, dict), "Error response JSON is not an object"
        except ValueError:
            pytest.fail("Response claimed to be JSON but could not be parsed")
