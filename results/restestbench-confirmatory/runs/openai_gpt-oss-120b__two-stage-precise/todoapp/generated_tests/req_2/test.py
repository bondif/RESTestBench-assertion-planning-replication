import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_register_login_and_create_todo_missing_title():
    # ------------------------------------------------------------------
    # 1. Register a new user
    # ------------------------------------------------------------------
    email = f"user-{uuid.uuid4()}@example.com"
    password = "TestPassword123!"

    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
    )
    # Planned assertion: registration returns HTTP 200
    assert register_resp.status_code == 200

    # ------------------------------------------------------------------
    # 2. Login with the same credentials
    # ------------------------------------------------------------------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
    )
    # Planned assertion: login returns HTTP 200
    assert login_resp.status_code == 200

    login_json = login_resp.json()
    # Planned assertion: response contains an accessToken
    assert "accessToken" in login_json
    token = login_json["accessToken"]
    auth_header = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # ------------------------------------------------------------------
    # 3. Attempt to create a Todo without the required "title" field
    # ------------------------------------------------------------------
    # The request body intentionally omits "title"
    todo_resp = requests.post(
        f"{BASE_URL}/todos",
        json={},  # empty body → missing required title
        headers=auth_header,
    )
    # Planned assertion: POST /todos returns HTTP 400
    assert todo_resp.status_code == 400

    # ------------------------------------------------------------------
    # 4. Verify the validation error details
    # ------------------------------------------------------------------
    error_json = todo_resp.json()
    # The response should follow ValidationProblemDetails schema
    # and contain an "errors" object with a message about the missing title.
    assert "errors" in error_json
    errors = error_json["errors"]
    # The key for the missing title is expected to be "title"
    assert "title" in errors
    # At least one error message should mention that the field is required
    title_errors = errors["title"]
    assert any("required" in msg.lower() for msg in title_errors)
