import uuid

import pytest
import requests


BASE_URL = "http://localhost:3000/api"
CREATE_USER_ENDPOINT = f"{BASE_URL}/users"


def _create_user(username: str, email: str, password: str) -> requests.Response:
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    return requests.post(CREATE_USER_ENDPOINT, json=payload)


def test_user_creation_rejects_duplicate_username_or_email():
    # ---- Arrange: generate unique user data ----
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "Password123!"

    # ---- Act 1: create the first user (should succeed) ----
    resp_first = _create_user(username, email, password)

    # ---- Assert 1: successful creation ----
    assert resp_first.status_code == 201, f"Expected 201, got {resp_first.status_code}"
    json_first = resp_first.json()
    assert isinstance(json_first, dict), "Response JSON should be an object"
    assert "user" in json_first, "Response must contain 'user' key"
    user_obj = json_first["user"]
    assert isinstance(user_obj, dict), "'user' should be an object"
    # required fields according to schema
    for field in ("email", "token", "username", "bio", "image"):
        assert field in user_obj, f"Missing field '{field}' in user response"
        assert isinstance(user_obj[field], str), f"Field '{field}' should be a string"

    # ---- Act 2: attempt to create a second user with the same username ----
    dup_username_email = f"dup_{unique_id}@example.com"
    resp_dup_username = _create_user(username, dup_username_email, password)

    # ---- Assert 2: duplicate username is rejected ----
    assert resp_dup_username.status_code == 422, (
        f"Expected 422 for duplicate username, got {resp_dup_username.status_code}"
    )
    json_dup_username = resp_dup_username.json()
    assert isinstance(json_dup_username, dict), "Error response must be JSON object"
    assert "errors" in json_dup_username, "Error response must contain 'errors' key"
    errors_dup_username = json_dup_username["errors"]
    assert isinstance(errors_dup_username, dict), "'errors' should be an object"
    # At least one error message should be present
    assert any(
        isinstance(v, list) and any(isinstance(msg, str) for msg in v)
        for v in errors_dup_username.values()
    ), "Error messages should be provided for duplicate username"

    # ---- Act 3: attempt to create a second user with the same email ----
    dup_email_username = f"dupuser_{unique_id}"
    resp_dup_email = _create_user(dup_email_username, email, password)

    # ---- Assert 3: duplicate email is rejected ----
    assert resp_dup_email.status_code == 422, (
        f"Expected 422 for duplicate email, got {resp_dup_email.status_code}"
    )
    json_dup_email = resp_dup_email.json()
    assert isinstance(json_dup_email, dict), "Error response must be JSON object"
    assert "errors" in json_dup_email, "Error response must contain 'errors' key"
    errors_dup_email = json_dup_email["errors"]
    assert isinstance(errors_dup_email, dict), "'errors' should be an object"
    # At least one error message should be present
    assert any(
        isinstance(v, list) and any(isinstance(msg, str) for msg in v)
        for v in errors_dup_email.values()
    ), "Error messages should be provided for duplicate email"
