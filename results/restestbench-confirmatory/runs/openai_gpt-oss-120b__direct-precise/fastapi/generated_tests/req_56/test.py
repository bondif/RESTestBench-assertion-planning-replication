import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_reset_password_invalid_new_password_length():
    """
    Attempt to reset password with a token and a new_password that is too short.
    The API should return a 422 Validation Error because the password does not meet
    the minimum length requirement (8 characters).
    """
    endpoint = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "fake-token",
        "new_password": "1234567",  # 7 characters, below the required 8
    }

    response = requests.post(endpoint, json=payload)

    # ---- Status code ----
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # ---- Content‑type ----
    ct = response.headers.get("Content-Type", "")
    assert "application/json" in ct, f"Response is not JSON (Content-Type: {ct})"

    # ---- Body structure ----
    data = response.json()
    assert isinstance(data, dict), "Response JSON is not an object"
    assert "detail" in data, "Response JSON missing 'detail' field"
    detail = data["detail"]
    assert isinstance(detail, list), "'detail' field is not a list"
    assert len(detail) > 0, "'detail' list is empty"

    # ---- Each error entry ----
    for err in detail:
        assert isinstance(err, dict), "Each error entry must be an object"
        for key in ("loc", "msg", "type"):
            assert key in err, f"Error entry missing '{key}' key"

    # ---- Specific validation for new_password length ----
    new_password_errors = [
        err for err in detail if isinstance(err.get("loc"), list) and "new_password" in err["loc"]
    ]
    assert new_password_errors, "No validation error reported for 'new_password' field"

    # The message should indicate a length problem; we check for typical wording
    length_msg_found = any(
        "ensure this value has at least 8 characters" in err["msg"].lower()
        or "minimum length" in err["msg"].lower()
        for err in new_password_errors
    )
    assert length_msg_found, (
        "Validation error message for 'new_password' does not mention minimum length "
        f"(messages: {[e['msg'] for e in new_password_errors]})"
    )
