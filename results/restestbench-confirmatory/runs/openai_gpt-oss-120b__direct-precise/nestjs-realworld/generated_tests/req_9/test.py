import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _create_user(username: str, email: str, password: str) -> requests.Response:
    """Helper to POST /users with the required payload."""
    url = f"{BASE_URL}/users"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    headers = {"Content-Type": "application/json"}
    return requests.post(url, json=payload, headers=headers)


def _assert_error_contains(response: requests.Response, expected_substring: str):
    """Assert that the error response contains the expected substring."""
    assert response.status_code == 400, f"Expected status 400, got {response.status_code}"
    try:
        data = response.json()
        # Conform to GenericErrorModel: {"errors": {"body": ["msg"]}}
        errors = data.get("errors", {})
        body_errors = errors.get("body", [])
        # body_errors may be a list of strings
        combined = " ".join(body_errors) if isinstance(body_errors, list) else str(body_errors)
    except ValueError:
        # Not JSON – fall back to raw text
        combined = response.text
    assert expected_substring in combined, f"Error message does not contain '{expected_substring}'. Got: {combined}"


def test_user_creation_uniqueness():
    # 1. Create the initial user – expect success (201)
    resp = _create_user(username="uniqueuser1", email="unique1@test.com", password="pass123")
    assert resp.status_code == 201, f"Expected 201 on first creation, got {resp.status_code}"
    data = resp.json()
    assert "user" in data, "Response JSON missing 'user' key"
    user = data["user"]
    assert isinstance(user, dict), "'user' should be a dict"
    assert user.get("username") == "uniqueuser1", "Returned username does not match"
    assert user.get("email") == "unique1@test.com", "Returned email does not match"

    # 2. Attempt to create another user with the same username but different email
    resp_dup_username = _create_user(username="uniqueuser1", email="different@test.com", password="pass123")
    _assert_error_contains(resp_dup_username, "Username and email must be unique")

    # 3. Attempt to create another user with a different username but the same email
    resp_dup_email = _create_user(username="differentuser", email="unique1@test.com", password="pass123")
    _assert_error_contains(resp_dup_email, "Username and email must be unique")
