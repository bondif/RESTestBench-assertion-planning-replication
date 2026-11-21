import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Register failed: {resp.status_code} {resp.text}"


def _login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "accessToken" in data, "Login response missing accessToken"
    return data["accessToken"]


def _create_todo(token: str, title: str) -> int:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, f"Create todo failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Create todo response is not a JSON object"
    assert "id" in data, "Created todo missing id"
    assert isinstance(data["id"], int), "Todo id is not an integer"
    assert data.get("title") == title, "Created todo title mismatch"
    return data["id"]


def test_update_todo_id_mismatch():
    # ---------- Arrange ----------
    # Unique test user
    test_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    test_password = "TestPass123!"

    # Register and obtain JWT
    _register_user(test_email, test_password)
    jwt = _login_user(test_email, test_password)

    # Create a todo and capture its generated ID
    original_id = _create_todo(jwt, "Sample Todo")

    # Build a mismatching payload (different id than the path parameter)
    mismatching_id = original_id + 1  # ensure different
    update_payload = {
        "id": mismatching_id,
        "title": "Updated Title",
        "isComplete": True,
    }

    # ---------- Act ----------
    put_resp = requests.put(
        f"{BASE_URL}/todos/{original_id}",
        json=update_payload,
        headers={"Authorization": f"Bearer {jwt}"},
    )

    # ---------- Assert ----------
    assert put_resp.status_code == 400, (
        f"Expected 400 Bad Request for ID mismatch, got "
        f"{put_resp.status_code} {put_resp.text}"
    )

    # Verify response follows ValidationProblemDetails schema (optional but strict)
    try:
        error_body = put_resp.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert isinstance(error_body, dict), "Error response is not a JSON object"
    # The spec defines possible fields; we check at least 'status' and 'title' exist
    assert "status" in error_body, "Error response missing 'status' field"
    assert error_body["status"] == 400, "Error response 'status' field is not 400"
    assert "title" in error_body, "Error response missing 'title' field"
    # 'errors' may be present; if so, ensure it's a dict
    if "errors" in error_body:
        assert isinstance(error_body["errors"], dict), "'errors' field is not an object"
