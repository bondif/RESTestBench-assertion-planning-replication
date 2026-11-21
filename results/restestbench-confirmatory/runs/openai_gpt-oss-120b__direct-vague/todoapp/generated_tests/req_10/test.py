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


def create_todo(token: str, title: str) -> int:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
        timeout=5,
    )
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo = resp.json()
    assert isinstance(todo, dict), "Todo response is not a JSON object"
    assert "id" in todo and isinstance(todo["id"], int), "Created todo missing integer id"
    return todo["id"]


def test_update_todo_id_mismatch_returns_bad_request():
    # ----- Arrange -----------------------------------------------------------
    test_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    test_password = "TestPass123!"

    register_user(test_email, test_password)
    token = login_user(test_email, test_password)

    original_id = create_todo(token, "Original Todo")

    # Mismatched ID: use a different integer (e.g., original_id + 999)
    mismatched_id = original_id + 999

    update_payload = {
        "id": mismatched_id,          # ID in body does NOT match path ID
        "title": "Updated Title",
        "isComplete": True,
    }

    # ----- Act ---------------------------------------------------------------
    resp = requests.put(
        f"{BASE_URL}/todos/{original_id}",
        json=update_payload,
        headers={"Authorization": f"Bearer {token}"},
        timeout=5,
    )

    # ----- Assert -------------------------------------------------------------
    # Expect HTTP 400 Bad Request due to ID mismatch
    assert resp.status_code == 400, f"Expected 400, got {resp.status_code}: {resp.text}"

    # Response should be JSON and follow ValidationProblemDetails schema
    try:
        body = resp.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert isinstance(body, dict), "Response body is not a JSON object"

    # Required fields in ValidationProblemDetails
    for field in ("type", "title", "status", "errors"):
        assert field in body, f"Missing field '{field}' in validation problem details"

    assert body["status"] == 400, "ValidationProblemDetails.status is not 400"
    assert isinstance(body["errors"], dict), "'errors' field is not an object"

    # Optional: ensure the error mentions the ID mismatch (implementation dependent)
    # Here we just check that at least one error message is present
    has_error_message = any(
        isinstance(msgs, list) and msgs for msgs in body["errors"].values()
    )
    assert has_error_message, "No error messages found in ValidationProblemDetails.errors"
