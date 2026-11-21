import uuid

import pytest
import requests


def test_register_duplicate_email():
    base_url = "http://localhost:8000"
    signup_url = f"{base_url}/api/v1/users/signup"

    # generate a unique email for the test run
    email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    payload = {
        "email": email,
        "password": "StrongPass123!",
        "full_name": "Test User",
    }

    # ---- first registration should succeed ----
    first_resp = requests.post(signup_url, json=payload)
    assert first_resp.status_code == 200, f"Expected 200 on first signup, got {first_resp.status_code}: {first_resp.text}"
    first_data = first_resp.json()
    assert isinstance(first_data, dict), "First response JSON is not an object"
    assert "email" in first_data and first_data["email"] == email, "Returned email does not match"
    assert "id" in first_data and isinstance(first_data["id"], str), "Returned user id is missing or not a string"

    # ---- second registration with the same email must be rejected ----
    second_resp = requests.post(signup_url, json=payload)
    assert second_resp.status_code == 422, f"Expected 422 on duplicate signup, got {second_resp.status_code}: {second_resp.text}"
    error_body = second_resp.json()
    assert isinstance(error_body, dict), "Error response JSON is not an object"
    assert "detail" in error_body, "Error response missing 'detail' field"
    assert isinstance(error_body["detail"], list), "'detail' field is not a list"

    # At least one validation error should mention the email field
    email_error_present = any(
        isinstance(item, dict)
        and "msg" in item
        and "email" in item["msg"].lower()
        for item in error_body["detail"]
    )
    assert email_error_present, f"No email‑related validation error found in detail: {error_body['detail']}"
