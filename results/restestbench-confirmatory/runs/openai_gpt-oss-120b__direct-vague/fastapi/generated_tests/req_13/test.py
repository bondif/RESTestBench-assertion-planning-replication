import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User"):
    """Helper to register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
        timeout=5,
    )
    assert resp.status_code == 200, f"User registration failed: {resp.text}"
    data = resp.json()
    # Verify required fields in the response
    assert isinstance(data, dict)
    assert "email" in data and data["email"] == email
    assert "id" in data and isinstance(data["id"], str)
    return data


def _login(email: str, password: str):
    """Helper to perform login and return the raw response."""
    return requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
        timeout=5,
    )


def test_login_rejects_wrong_password():
    # Arrange: create a unique test user
    test_email = f"test-{uuid.uuid4()}@example.com"
    correct_password = "CorrectPass123!"
    wrong_password = "WrongPass123!"

    _register_user(email=test_email, password=correct_password)

    # Act & Assert: successful login with correct credentials
    success_resp = _login(email=test_email, password=correct_password)
    assert success_resp.status_code == 200, f"Expected 200, got {success_resp.status_code}"
    success_json = success_resp.json()
    assert isinstance(success_json, dict)
    assert "access_token" in success_json
    assert isinstance(success_json["access_token"], str)
    # token_type is optional in schema (default "bearer")
    if "token_type" in success_json:
        assert isinstance(success_json["token_type"], str)

    # Act: attempt login with an incorrect password
    fail_resp = _login(email=test_email, password=wrong_password)

    # Assert: login must be rejected
    # The API should not return 200; typical FastAPI returns 401 for bad credentials
    assert fail_resp.status_code != 200, (
        f"Login with wrong password should not succeed, got {fail_resp.status_code}"
    )
    # Expect a JSON body with a 'detail' field describing the error
    try:
        fail_json = fail_resp.json()
    except ValueError:
        pytest.fail("Failed login response is not valid JSON")
    assert isinstance(fail_json, dict), "Failed login response JSON is not an object"
    assert "detail" in fail_json, "Failed login response missing 'detail' field"
    # The detail can be a string or a list of error objects; check for common patterns
    detail = fail_json["detail"]
    if isinstance(detail, list):
        # FastAPI validation errors are lists of objects; ensure at least one entry
        assert len(detail) > 0, "Detail list is empty"
        for entry in detail:
            assert isinstance(entry, dict), "Detail entry is not an object"
            assert "msg" in entry, "Detail entry missing 'msg'"
    else:
        # For authentication errors FastAPI returns a plain string
        assert isinstance(detail, str), "Detail field is not a string"
        assert "Incorrect" in detail or "invalid" in detail.lower(), (
            f"Unexpected error message: {detail}"
        )
