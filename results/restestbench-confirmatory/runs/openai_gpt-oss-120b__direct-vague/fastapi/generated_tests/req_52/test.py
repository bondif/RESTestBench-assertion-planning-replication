import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str, full_name: str) -> dict:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    return resp.json()


def _login(email: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Token not present in login response"
    return data["access_token"]


def _patch_password(token: str, current_password: str, new_password: str) -> requests.Response:
    """Attempt to update the password for the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"current_password": current_password, "new_password": new_password}
    return requests.patch(
        f"{BASE_URL}/api/v1/users/me/password", json=payload, headers=headers
    )


def test_update_password_rejects_short_current_password():
    """
    Password update must reject a `current_password` that is only 7 characters long.
    Expected result: HTTP 422 with a validation error describing the minimum length.
    """
    # ----- Arrange -----------------------------------------------------------
    # Create a unique test user
    unique_id = uuid.uuid4().hex[:8]
    email = f"test_user_{unique_id}@example.com"
    original_password = "StrongPass123"  # meets min length (>=8)
    full_name = "Test User"

    _signup_user(email=email, password=original_password, full_name=full_name)

    # Authenticate to obtain a JWT token
    token = _login(email=email, password=original_password)

    # Define a too‑short current password (7 characters) and a valid new password
    short_current = "short7"          # length == 7
    valid_new = "NewStrongPass123"    # length >= 8

    # ----- Act ---------------------------------------------------------------
    response = _patch_password(
        token=token, current_password=short_current, new_password=valid_new
    )

    # ----- Assert ------------------------------------------------------------
    # 1. HTTP status must be 422 Unprocessable Entity
    assert response.status_code == 422, f"Expected 422, got {response.status_code}: {response.text}"

    # 2. Response must be JSON with a `detail` field containing validation errors
    json_body = response.json()
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "'detail' key missing in validation error response"
    assert isinstance(json_body["detail"], list), "'detail' is not a list"

    # 3. At least one error entry must refer to `current_password` length violation
    matching_errors = [
        err
        for err in json_body["detail"]
        if isinstance(err, dict)
        and err.get("loc") == ["body", "current_password"]
        and "ensure this value has at least 8 characters" in err.get("msg", "")
    ]
    assert matching_errors, (
        "Expected a validation error for 'current_password' length, "
        f"got details: {json_body['detail']}"
    )

    # 4. The error type should correspond to Pydantic's min_length error
    for err in matching_errors:
        assert err.get("type") == "value_error.any_str.min_length", (
            f"Unexpected error type for current_password: {err.get('type')}"
        )
